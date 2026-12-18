
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
from fastapi.middleware.cors import CORSMiddleware
from agent import run_agent
from typing import Optional
from uuid import UUID
from database import (
    create_conversation,
    get_conversation_history,
    save_messages,
    list_conversations,
    delete_conversation
)

app = FastAPI(
    title="AI Agent API",
    description="A multi-tool AI agent powered by Ollama.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request data validation
class ChatRequest(BaseModel):
    message: str
    conversation_id: str


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AI Agent API"
    }


# Chat endpoint


@app.post("/chat")
def chat(request: ChatRequest):

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    try:
        # Ensure the conversation exists
        create_conversation(request.conversation_id)

        # Retrieve saved history from PostgreSQL
        history = get_conversation_history(
            request.conversation_id
        )

        # Run the AI agent with previous messages
        answer, updated_history = run_agent(
            request.message,
            history
        )

        # Save only the newly generated messages
        new_messages = updated_history[len(history):]

        save_messages(
            request.conversation_id,
            new_messages
        )

        return {
            "success": True,
            "conversation_id": str(request.conversation_id),
            "user_message": request.message,
            "ai_response": answer
        }

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Unable to communicate with Ollama."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred."
        )



@app.get("/conversations/{conversation_id}/messages")
def get_messages(conversation_id: UUID):

    try:
        history = get_conversation_history(conversation_id)

        visible_messages = [
            {
                "role": message.get("role"),
                "content": message.get("content")
            }
            for message in history
            if (
                message.get("role") in ["user", "assistant"]
                and message.get("content")
            )
        ]

        return {
            "success": True,
            "conversation_id": str(conversation_id),
            "messages": visible_messages
        }

    except Exception as error:
        print("Conversation retrieval error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve conversation history."
        )

    
@app.get("/conversations")
def get_conversations():
    try:
        conversations = list_conversations()

        return {
            "success": True,
            "conversations": conversations
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve conversations."
        )


@app.delete("/conversations/{conversation_id}")
def remove_conversation(conversation_id: UUID):
    try:
        deleted = delete_conversation(conversation_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )

        return {
            "success": True,
            "message": "Conversation deleted successfully."
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Failed to delete conversation."
        )

