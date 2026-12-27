import logging

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from app.models import User
from app.services.auth_service import (
    get_current_user,
    bearer_scheme
)
from app.agent.genie import run_genie
from app.agent.memory import reset_conversation


router = APIRouter(
    prefix="/api/chat",
    tags=["Genie AI"]
)

logger = logging.getLogger(__name__)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@router.post("")
async def chat(
    request: ChatRequest,
    user: User = Depends(get_current_user),
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):

    profile = {
        "name": user.name,
        "diet": user.diet,
        "allergens": user.allergens,
        "budget": user.budget,
        "city": user.city,
        "address": user.address
    }

    try:
        return await run_genie(
            user_id=user.id,
            token=credentials.credentials,
            message=request.message,
            profile=profile
        )

    except Exception as exc:
        logger.error("Genie error: %s", type(exc).__name__)

        raise HTTPException(
            status_code=503,
            detail="Genie is temporarily unavailable. Please try again."
        )


@router.post("/reset")
def reset(user: User = Depends(get_current_user)):
    reset_conversation(user.id)

    return {
        "message": "Conversation reset successfully"
    }

from fastapi.responses import StreamingResponse
from app.agent.streaming import stream_genie


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    user=Depends(get_current_user),
    credentials=Depends(bearer_scheme)
):
    profile = {
        "name": user.name,
        "diet": user.diet,
        "allergens": user.allergens,
        "budget": user.budget,
        "city": user.city,
        "address": user.address
    }

    return StreamingResponse(
        stream_genie(
            user_id=user.id,
            token=credentials.credentials,
            message=request.message,
            profile=profile
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )
