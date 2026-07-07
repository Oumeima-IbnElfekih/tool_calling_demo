#  Secure AI Agent - Tool Calling with Groq API

## Description

This project demonstrates how to build a simple **AI Agent with Tool
Calling** using the **Groq API**.

The Large Language Model (LLM) can:

-   understand user requests;
-   select the appropriate tool automatically;
-   send parameters to the tool;
-   receive the execution result;
-   generate the final answer.

The project implements enterprise security concepts:

-   Tool classification (READ / WRITE / SEND)
-   Least privilege principle
-   Human approval workflow
-   Error handling
-   Logging
-   Idempotent write operations

-------------------------------------------------------------------
# 🐍 Requirements

## Python Version

Recommended:

    Python >= 3.10

Check your version:

``` bash
python --version
```

------------------------------------------------------------------------

# ⚙️ Create Virtual Environment

## Windows

Create the environment:

``` bash
python -m venv venv
```

Activate:

``` bash
venv\\Scripts\\activate
```

You should see:

    (venv)

------------------------------------------------------------------------

## Linux / macOS

Create:

``` bash
python3 -m venv venv
```

Activate:

``` bash
source venv/bin/activate
```

------------------------------------------------------------------------

# 📦 Install Dependencies

Upgrade pip:

``` bash
python -m pip install --upgrade pip
```

Install packages:

``` bash
pip install -r requirements.txt
```

------------------------------------------------------------------------

# 🔑 Configure Groq API Key

Create a file:

    .env

at the project root.

Add:

``` env
GROQ_API_KEY=your_groq_api_key_here
```

Example:

``` env
GROQ_API_KEY=gsk_xxxxxxxxxxxxx
```

Never commit this file to GitHub.

------------------------------------------------------------------------

