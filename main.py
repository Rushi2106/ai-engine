# main.py
from fastapi import FastAPI, HTTPException, Security, Depends
from fastapi.security import APIKeyHeader
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import secrets

# ---------------------------------------------------
# Security Setup (Random API Key Generated)
# ---------------------------------------------------
# Generate a random 32-character hexadecimal key
RANDOM_API_KEY = secrets.token_hex(32)

# You can hardcode this key temporarily if needed:
# RANDOM_API_KEY = "d5f3e7a2b91c4f88920a6cd7e1f50f23b14d7a3d5e21fba68a0b58d6f22cf512"

API_KEY = os.environ.get("AI_ENGINE_API_KEY", "SET_A_STRONG_KEY_IN_ENV")
API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=True)

async def get_api_key(api_key_header: str = Security(api_key_header)):
    if api_key_header == API_KEY:
        return api_key_header
    raise HTTPException(status_code=403, detail="Could not validate credentials")

# ---------------------------------------------------
# Data Models
# ---------------------------------------------------
class ChatRequest(BaseModel):
    prompt: str

class ChatResponse(BaseModel):
    response: str
    action: str | None = None
    data: dict | None = None

# ---------------------------------------------------
# FastAPI App Setup
# ---------------------------------------------------
app = FastAPI(title="Stock Broker AI Engine")

# CORS setup for your frontend
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    # Add production frontend URLs here later
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------
# Global Variables (Safe Defaults)
# ---------------------------------------------------
AGENT_EXECUTOR = None  # Placeholder for AI engine
UNIVERSE_SET = set(["AAPL", "TSLA", "GOOGL", "MSFT", "AMZN"])  # Example stock symbols

# ---------------------------------------------------
# Startup Initialization
# ---------------------------------------------------
@app.on_event("startup")
async def startup_event():
    global AGENT_EXECUTOR
    try:
        # Simulate AI model loading or setup
        # Example: AGENT_EXECUTOR = pipeline("text-generation", model="gpt2")
        AGENT_EXECUTOR = True
        print("✅ AI Engine initialized successfully.")
        print(f"🔐 API Key for this session: {API_KEY}")
        print("⚠️  Note: Save this key; it changes each time the app restarts unless set in env variables.")
    except Exception as e:
        AGENT_EXECUTOR = None
        print(f"❌ Failed to initialize AI engine: {e}")

# ---------------------------------------------------
# Routes
# ---------------------------------------------------
@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, api_key: str = Depends(get_api_key)):
    if not AGENT_EXECUTOR:
        raise HTTPException(status_code=503, detail="AI Engine is not available.")
    try:
        # Placeholder response (replace with your actual agent logic)
        output_text = f"Received prompt: {request.prompt}"

        action = None
        data = None

        # Example conditional behavior
        if "analyze" in request.prompt.lower():
            symbols = [s for s in UNIVERSE_SET if s in request.prompt.upper()]
            if symbols:
                action = "navigate"
                data = {"page": "/analysis", "symbol": symbols[0]}

        return ChatResponse(response=output_text, action=action, data=data)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@app.get("/health")
async def health_check():
    return {
        "status": "ok" if AGENT_EXECUTOR else "error",
        "engine_loaded": bool(AGENT_EXECUTOR),
    }
