from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.conversation_service import process_message
import json
from fastapi.responses import StreamingResponse
from app.conversation_service import stream_message


# Chat router
router = APIRouter(prefix="/chat", tags=["Chat"])


# Request validation
class ChatRequest(BaseModel):
    message: str
    mode: Literal["mentor", "developer"]
    conversation_id: int | None = None
    project_id: int | None = None


# Process incoming messages
@router.post("/message")
def send_message(request: ChatRequest):
    try:
        return process_message(
            message=request.message,
            mode=request.mode,
            conversation_id=request.conversation_id,
            project_id=request.project_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

# Stream Astra's response
@router.post("/stream")
def stream_chat(request: ChatRequest):

    def generate():
        try:
            for event in stream_message(
                message=request.message,
                mode=request.mode,
                conversation_id=request.conversation_id,
                project_id=request.project_id,
            ):
                yield json.dumps(event) + "\n"

        except Exception:
            yield json.dumps({
                "type": "error",
                "content": "Astra's response failed."
            }) + "\n"

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache"},
    )