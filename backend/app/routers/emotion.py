"""
情绪表情 API 路由
- 获取所有可用表情列表
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import Emotion
from ..schemas import EmotionOut

router = APIRouter(prefix="/api/emotions", tags=["表情"])


@router.get("/", response_model=List[EmotionOut])
def list_emotions(db: Session = Depends(get_db)):
    """
    获取所有可用表情列表
    
    前端在"写日记"页面调用此接口，展示表情选择器
    预设 10 种：😊开心 🥰幸福 🤩期待 😌平静 😫疲惫 😢难过 😡生气 😰焦虑 🙏感恩 🥺委屈
    """
    emotions = db.query(Emotion).all()
    return emotions
