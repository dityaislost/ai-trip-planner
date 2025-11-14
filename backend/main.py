import sys
import os
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.agents.orchestrator import orchestrate_trip_plan
from backend.agents.chatbot import chatbot_response
import uvicorn

# Ensure import path works on Railway + local
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

app = FastAPI(title="AI Trip Planner API", version="1.1")

MIN_BUDGET = 4000

# ------------------------------------------------
# ENABLE CORS (VERY IMPORTANT FOR FRONTEND INTEGRATION)
# ------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # allow frontend on any domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------------------------
# REQUEST SCHEMAS
# ------------------------------------------------
class TripRequest(BaseModel):
    destination: str
    days: int
    budget: int
    interests: list[str]
    travellers: int = 1
    start_date: str     # YYYY-MM-DD
    end_date: str       # YYYY-MM-DD


class ChatRequest(BaseModel):
    message: str


# ------------------------------------------------
# ROOT ENDPOINT
# ------------------------------------------------
@app.get("/")
def root():
    return {"status": "ok", "message": "AI Trip Planner Backend is running!"}


# ------------------------------------------------
# PLAN TRIP ENDPOINT (VALIDATED + FIXED)
# ------------------------------------------------
@app.post("/plan_trip")
async def plan_trip(req: TripRequest):

    # Validate travellers
    if req.travellers < 1:
        return {"error": "travellers must be at least 1."}

    # Validate minimum budget
    if req.budget < MIN_BUDGET:
        return {"error": f"Budget too low. Minimum allowed is ₹{MIN_BUDGET}."}

    # Validate dates
    try:
        sd = datetime.strptime(req.start_date, "%Y-%m-%d")
        ed = datetime.strptime(req.end_date, "%Y-%m-%d")

        if ed <= sd:
            return {"error": "end_date must be AFTER start_date."}

        # Auto-correct days if user enters wrong value
        calculated_days = (ed - sd).days
        if calculated_days != req.days:
            req.days = calculated_days  # override safely

    except ValueError:
        return {"error": "Invalid date format. Use YYYY-MM-DD."}

    # Call orchestrator
    result = await orchestrate_trip_plan(req)
    return result


# ------------------------------------------------
# CHAT ENDPOINT
# ------------------------------------------------
@app.post("/chat")
async def chat(req: ChatRequest):
    reply = await chatbot_response(req.message)
    if not reply:
        return {"response": "AI error occurred. Try again."}
    return {"response": reply}


# ------------------------------------------------
# LOCAL DEV SERVER
# ------------------------------------------------
if __name__ == "__main__":
    print("✅ Starting AI Trip Planner API on http://127.0.0.1:8000 ...")
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
