# AI Workflow Assistant

An AI-powered conversational workflow assistant built with **Python, FastAPI, Ollama, Qwen 2.5, Next.js, and PostgreSQL**.

It can understand natural-language requests, select appropriate Python tools, execute tasks, and maintain persistent conversation history.

## Overview

AI Workflow Assistant explores how an AI agent can go beyond generating text and perform useful tasks through tool execution.

The application combines a locally hosted language model with Python functions, a FastAPI backend, a Next.js frontend, and PostgreSQL-based conversation storage.

## Features

- **AI-powered conversations:** Interact with a locally hosted Qwen 2.5 model through Ollama.
- **Tool calling:** Select and execute Python functions based on user requests.
- **GST calculation:** Calculate GST using a Python function.
- **Addition:** Perform mathematical addition.
- **Discount calculation:** Calculate discounted prices.
- **Text analysis:** Analyze user-provided text.
- **Action item extraction:** Extract actionable items from text.
- **Persistent conversation memory:** Save and retrieve conversation history using PostgreSQL.
- **REST API:** Handle frontend requests through FastAPI.
- **Web interface:** Chat with the assistant through a Next.js application.

## Technology Stack

| Component        | Technology        |
| ---------------- | ----------------- |
| Frontend         | Next.js, React.js |
| Backend          | Python, FastAPI   |
| AI Runtime       | Ollama            |
| Language Model   | Qwen 2.5 3B       |
| Database         | PostgreSQL        |
| Database Driver  | Psycopg           |
| Containerization | Docker            |
| Styling          | Tailwind CSS      |

## Architecture and Workflow

1. The user submits a message through the Next.js frontend.
2. The frontend sends the request to the FastAPI backend.
3. The backend retrieves the conversation history from PostgreSQL.
4. The request is processed by the Qwen 2.5 model through Ollama.
5. If a tool is needed, the agent selects the appropriate Python function.
6. The backend executes the function and obtains its result.
7. The tool result is sent back to the AI model to generate a natural-language response.
8. The conversation is stored in PostgreSQL and the response is returned to the frontend.

## Project Structure

```text
ollama-python/
│
├── agent.py
├── database.py
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
└── frontend/
    ├── app/
    ├── public/
    ├── package.json
    └── .env.example
```

## Prerequisites

Install the following before running the project:

- Python 3.10 or newer
- Node.js and npm
- Ollama
- PostgreSQL
- Docker (optional, if using a containerized PostgreSQL setup)

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Pritam-006/ai-workflow-assistant.git

cd ai-workflow-assistant
```

### 2. Set up the Python backend

Create and activate a virtual environment.

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create your backend `.env` file using `.env.example` as a reference.

Set your PostgreSQL connection string:

```env
DATABASE_URL=postgresql://USERNAME:PASSWORD@localhost:5433/DATABASE_NAME
```

Replace the placeholders with your own PostgreSQL credentials and database name.

### 4. Set up Ollama

Install Ollama from:

https://ollama.com/

Pull the required model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running and the model is available locally.

### 5. Set up PostgreSQL

Start PostgreSQL and create/configure a database.

If using Docker, ensure that your database is accessible at the host and port specified in `DATABASE_URL`.

### 6. Start the backend

From the project root, with the Python virtual environment activated:

```bash
uvicorn main:app --reload --port 8000
```

The backend API will be available at:

http://localhost:8000

FastAPI interactive API documentation:

http://localhost:8000/docs

### 7. Set up the frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create `frontend/.env.local` using `frontend/.env.example` as a reference.

Set:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Start the development server:

```bash
npm run dev
```

The frontend will be available at:

http://localhost:3000

## Running the Application

Make sure the following services are running:

| Service              | Address                    |
| -------------------- | -------------------------- |
| Next.js Frontend     | http://localhost:3000      |
| FastAPI Backend      | http://localhost:8000      |
| FastAPI Swagger Docs | http://localhost:8000/docs |
| Ollama API           | http://localhost:11434     |
| PostgreSQL           | localhost:5433             |

## Learning Outcomes

Through this project, I explored:

- Building AI agents with Python.
- Integrating locally hosted LLMs.
- Implementing tool calling and function execution.
- Developing REST APIs using FastAPI.
- Managing persistent conversation history with PostgreSQL.
- Connecting a Next.js frontend to a Python backend.
- Working with Docker and local development environments.

## Future Improvements

- Add more useful Python tools.
- Improve tool selection and execution.
- Add authentication and user management.
- Improve error handling and validation.
- Support additional language models.
- Explore more advanced agent workflows.

## Author

**Pritam Das**

GitHub: https://github.com/Pritam-006

---

_Built to explore practical AI agent development, LLM integration, tool execution, and full-stack application development._
