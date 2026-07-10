"""
AI 情绪助理 — 对话 API
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from typing import Optional, List

from ..database import get_db
from ..models import Couple
from ..services.emotion_assistant import get_assistant

router = APIRouter(prefix="/api/assistant", tags=["AI助理"])


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000, description="用户的消息")
    history: Optional[List[ChatMessage]] = Field(
        default=[], description="历史对话记录"
    )


class ChatResponse(BaseModel):
    reply: str = Field(..., description="AI 的回复")
    context_used: str = Field(..., description="使用了多少上下文")
    model: str = Field(..., description="使用的模型")


@router.post("/chat", response_model=ChatResponse)
def chat_with_assistant(
    req: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    与 AI 情绪助理"小暖"对话
    
    小暖会自动加载最近 30 天的日记作为上下文，
    你可以自由提问关于情绪、关系、建议等任何问题。
    
    示例问题：
    - "我们最近感情怎么样？"
    - "TA 这周情绪有什么变化？"
    - "给我一些增进感情的建议"
    """
    couple = db.query(Couple).first()
    if not couple:
        couple = Couple(name="我们的日记")
        db.add(couple)
        db.commit()

    # 转换历史消息
    history = [{"role": m.role, "content": m.content} for m in (req.history or [])]

    result = get_assistant().chat(
        db=db,
        couple_id=couple.id,
        user_message=req.message,
        chat_history=history,
    )

    return ChatResponse(**result)
