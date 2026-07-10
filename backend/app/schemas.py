"""
Pydantic Schemas — 请求/响应数据模型
FastAPI 用这些来做数据校验和 API 文档自动生成
"""
from pydantic import BaseModel, Field, field_validator
from datetime import date, datetime
from typing import Optional, List


# =============================================
# Emotion（表情）
# =============================================
class EmotionOut(BaseModel):
    """表情响应（返回给前端）"""
    id: int
    name: str
    emoji: str
    category: str
    color: str

    model_config = {"from_attributes": True}


# =============================================
# Diary（日记）
# =============================================
class DiaryCreate(BaseModel):
    """创建日记的请求体"""
    user_id: int = Field(..., ge=1, le=2, description="1=用户1, 2=用户2")
    emotion_id: int = Field(..., description="选择的表情ID")
    diary_date: date = Field(..., description="日记日期 YYYY-MM-DD")
    title: Optional[str] = Field(None, max_length=200, description="日记标题")
    content: str = Field(..., min_length=1, description="日记正文")
    is_private: bool = Field(False, description="是否仅自己可见")

    @field_validator("diary_date")
    @classmethod
    def date_not_future(cls, v: date) -> date:
        """日记日期不能是未来"""
        if v > date.today():
            raise ValueError("日记日期不能是未来日期")
        return v


class DiaryUpdate(BaseModel):
    """更新日记的请求体（所有字段可选）"""
    emotion_id: Optional[int] = None
    title: Optional[str] = None
    content: Optional[str] = None
    is_private: Optional[bool] = None


class EmotionAnalysisOut(BaseModel):
    """AI 分析结果"""
    id: int
    sentiment_score: Optional[float]
    joy_score: float
    sadness_score: float
    anger_score: float
    love_score: float
    anxiety_score: float
    keywords: Optional[List[str]]
    ai_insight: Optional[str]
    suggestion: Optional[str]
    model_used: Optional[str]
    analyzed_at: Optional[datetime]

    model_config = {"from_attributes": True}


class DiaryOut(BaseModel):
    """日记响应（包含关联的表情和分析结果）"""
    id: int
    user_id: int
    diary_date: date
    title: Optional[str]
    content: str
    is_private: bool
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    emotion: Optional[EmotionOut] = None         # 关联的表情对象
    analyses: Optional[List[EmotionAnalysisOut]] = []  # 关联的 AI 分析

    model_config = {"from_attributes": True}


# =============================================
# Calendar（日历视图）
# =============================================
class CalendarEntry(BaseModel):
    """日历上一天的摘要信息"""
    date: date
    user1_emotion: Optional[EmotionOut] = None   # 用户1的表情
    user2_emotion: Optional[EmotionOut] = None   # 用户2的表情
    has_diary: bool = False                      # 当天是否有日记


class CalendarResponse(BaseModel):
    """月历响应"""
    couple_id: int
    year: int
    month: int
    entries: List[CalendarEntry]


# =============================================
# Couple（情侣配对）
# =============================================
class CoupleOut(BaseModel):
    """配对信息响应"""
    id: int
    name: str
    user1_name: str
    user2_name: str
    user1_avatar: str
    user2_avatar: str
    created_at: Optional[datetime]

    model_config = {"from_attributes": True}


class CoupleCreate(BaseModel):
    """创建配对"""
    name: str = Field(..., min_length=1, max_length=100)
    user1_name: str = "我"
    user2_name: str = "TA"
    user1_avatar: str = "👦"
    user2_avatar: str = "👦"
