from fastapi import APIRouter
from app.schemas.request import ChatRequest
from app.services.workflow_orchestrator import workflow_orchestrator

router = APIRouter()

@router.post("/chat")
def chat(request: ChatRequest):
    return workflow_orchestrator.process(
        request.session_id,
        request.message
    )