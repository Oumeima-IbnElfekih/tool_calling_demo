import os
import json

from datetime import datetime

from dotenv import load_dotenv
from groq import Groq



# ======================================================
# 1. Connexion Groq
# ======================================================


load_dotenv()


client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)



# ======================================================
# 2. Catalogue des outils
# ======================================================


tools = [


# ============================
# OUTIL READ
# ============================


{
"type":"function",

"function":{

"name":"search_policy",

"description":
"""
Consulter les procédures internes RH.

Cet outil est uniquement en lecture.
Il ne modifie aucune donnée.

Utiliser pour rechercher :
- congés
- télétravail
- règles internes

Ne jamais utiliser pour créer ou modifier une demande.
""",


"parameters":{

"type":"object",

"properties":{

"topic":{

"type":"string",

"description":
"Sujet recherché dans les procédures"

}

},


"required":[
"topic"
]

}

}

},



# ============================
# OUTIL WRITE
# ============================


{
"type":"function",

"function":{

"name":"create_ticket",

"description":
"""
Créer un ticket support informatique.

Cet outil modifie le système.

Avant utilisation vérifier :
- que la demande est valide
- que les informations sont complètes

Retourne un identifiant de ticket.
""",


"parameters":{

"type":"object",

"properties":{

"title":{

"type":"string"

},


"description":{

"type":"string"

},


"request_id":{

"type":"string",

"description":
"Identifiant unique pour éviter les doublons"

}

},


"required":[
"title",
"description",
"request_id"
]

}

}

},



# ============================
# OUTIL SEND
# ============================


{
"type":"function",

"function":{


"name":"send_email",


"description":
"""
Envoyer un email externe.

OUTIL CRITIQUE.

Une validation humaine obligatoire
est nécessaire avant exécution.

Ne jamais appeler automatiquement
cet outil sans confirmation.
""",


"parameters":{

"type":"object",

"properties":{


"recipient":{

"type":"string"

},


"subject":{

"type":"string"

},


"body":{

"type":"string"

}

},


"required":[
"recipient",
"subject",
"body"
]


}

}

}

]

# ======================================================
# 3. Implémentation Python des outils
# ======================================================

def search_policy(topic):


    policies={

        "congé":
        "Chaque employé possède 25 jours de congés annuels.",


        "télétravail":
        "Le télétravail est autorisé 2 jours par semaine.",


        "sécurité":
        "Les mots de passe doivent être changés tous les 90 jours."

    }


    result = policies.get(

        topic.lower(),

        "Aucune procédure trouvée."

    )


    return {

        "topic":topic,

        "information":result

    }



# Base simulée

tickets={}



def create_ticket(title, description, request_id):


    # idempotence

    if request_id in tickets:


        return {

            "status":
            "already_exists",

            "ticket_id":
            tickets[request_id]

        }



    ticket_id = len(tickets)+1000


    tickets[request_id]=ticket_id


    return {


        "status":
        "created",


        "ticket_id":
        ticket_id,


        "title":
        title

    }




def send_email(recipient, subject, body):


    return {


        "status":
        "sent",


        "recipient":
        recipient,


        "message":
        "Email envoyé avec succès"

    }



# ======================================================
# 4. Sécurité des outils
# ======================================================


TOOLS_SECURITY={


"search_policy":{


"type":"READ",

"risk":"LOW",

"confirmation":False

},



"create_ticket":{


"type":"WRITE",

"risk":"MEDIUM",

"confirmation":False

},



"send_email":{


"type":"SEND",

"risk":"HIGH",

"confirmation":True

}

}



available_functions={


"search_policy":
search_policy,


"create_ticket":
create_ticket,


"send_email":
send_email

}



# ======================================================
# 5. Logging
# ======================================================


def write_log(tool,args,result):


    log={


        "time":
        str(datetime.now()),


        "tool":
        tool,


        "arguments":
        args,


        "result":
        result

    }



    with open(

        "agent_logs.json",

        "a",

        encoding="utf8"

    ) as f:


        f.write(

            json.dumps(
                log,
                ensure_ascii=False
            )

            +"\n"

        )



# ======================================================
# 6. Security Layer
# ======================================================


def execute_tool(name,args):


    security=TOOLS_SECURITY.get(name)



    if security is None:


        return {

        "error":
        "Outil interdit"

        }




    # Validation humaine

    if security["confirmation"]:


        print("\n===================")

        print("⚠️ ACTION SENSIBLE")

        print("Outil :",name)

        print("Arguments :",args)


        confirm=input(

        "Confirmer l'action ? (oui/non) : "

        )



        if confirm.lower()!="oui":


            return {

            "status":
            "cancelled",

            "message":
            "Action refusée"

            }



    try:


        result=available_functions[name](**args)



        write_log(
            name,
            args,
            result
        )


        return result



    except Exception as e:


        error={


        "status":
        "error",


        "message":
        str(e)

        }


        write_log(
            name,
            args,
            error
        )


        return error



# ======================================================
# 7. Agent Tool Calling
# ======================================================


def chat(user_message):


    messages=[


    {

    "role":"system",

    "content":
    """
Tu es un agent IA d'entreprise.

Tu peux utiliser uniquement les outils fournis.

Règles :

- search_policy :
  lecture uniquement.

- create_ticket :
  modification du système.

- send_email :
  nécessite toujours confirmation humaine.

Ne jamais inventer un résultat.
Si un outil échoue, explique clairement l'erreur.
"""

    },


    {

    "role":"user",

    "content":user_message

    }

    ]




    while True:


        response=client.chat.completions.create(


        model="llama-3.3-70b-versatile",


        messages=messages,


        tools=tools,


        tool_choice="auto",


        temperature=0


        )



        message=response.choices[0].message



        if not message.tool_calls:


            print("\nRéponse finale :")

            print(message.content)

            break




        messages.append(message)



        for call in message.tool_calls:


            name=call.function.name


            args=json.loads(

                call.function.arguments

            )


            print("\n----------------")

            print("Appel outil :",name)

            print("Arguments :",args)



            result=execute_tool(

                name,

                args

            )


            print("Résultat :",result)



            messages.append(

            {


            "role":"tool",


            "tool_call_id":
            call.id,


            "content":
            json.dumps(
                result,
                ensure_ascii=False
            )

            }

            )




# ======================================================
# 8. Tests
# ======================================================


if __name__=="__main__":



    chat(
    "Quelle est la règle de télétravail ?"
    )


    chat(
    """
    Crée un ticket support.
    Mon ordinateur ne démarre plus.
    """
    )


    chat(
    """
    Envoie un email au directeur
    pour signaler une panne serveur.
    """
    )