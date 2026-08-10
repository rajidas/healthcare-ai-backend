from fastapi import APIRouter
from app.agents.intent_agent import intent_agent

router = APIRouter(
    prefix="/test",
    tags=["Test"]
)
@router.get("/intent")
def detect(message: str):
    result = intent_agent.classify(message)
    return result.model_dump()
