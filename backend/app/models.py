"""
SQLAlchemy ORM 模型
映射到 PostgreSQL 的四张核心表
"""
from sqlalchemy import (
    Column, Integer, String, Float, Text, Boolean, Date,
    DateTime, ForeignKey, ARRAY, Index, UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base


class Emotion(Base):
    """
    表情枚举表
    预设 10 种情绪：开心😊 幸福🥰 期待🤩 平静😌 疲惫😫 难过😢 生气😡 焦虑😰 感恩🙏 委屈🥺
    """
    __tablename__ = "emotions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, comment="表情名称")
    emoji = Column(String(10), nullable=False, comment="emoji 字符")
    category = Column(String(20), nullable=False, comment="positive/neutral/negative")
    color = Column(String(7), nullable=False, comment="日历显示颜色 #RRGGBB")

    # 反向关系：一个表情可以被多篇日记使用
    diaries = relationship("Diary", back_populates="emotion")

    def __repr__(self):
        return f"<Emotion {self.emoji} {self.name}>"


class Couple(Base):
    """
    情侣配对表
    记录一对情侣的基本信息
    """
    __tablename__ = "couples"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="配对名称")
    user1_name = Column(String(50), default="TA", comment="用户1昵称")
    user2_name = Column(String(50), default="TA", comment="用户2昵称")
    user1_avatar = Column(String(10), default="👦", comment="用户1头像")
    user2_avatar = Column(String(10), default="👦", comment="用户2头像")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 反向关系
    diaries = relationship("Diary", back_populates="couple")


class Diary(Base):
    """
    日记表
    核心表：记录每天每人写的日记
    """
    __tablename__ = "diaries"

    id = Column(Integer, primary_key=True, index=True)
    couple_id = Column(Integer, ForeignKey("couples.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, nullable=False, comment="1=用户1, 2=用户2")
    emotion_id = Column(Integer, ForeignKey("emotions.id"), nullable=True)
    diary_date = Column(Date, nullable=False, comment="日记日期")
    title = Column(String(200), comment="日记标题")
    content = Column(Text, nullable=False, comment="日记正文")
    is_private = Column(Boolean, default=False, comment="是否仅自己可见")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # 关系
    couple = relationship("Couple", back_populates="diaries")
    emotion = relationship("Emotion", back_populates="diaries")
    analyses = relationship("EmotionAnalysis", back_populates="diary", cascade="all, delete-orphan")

    # 表级约束和索引
    __table_args__ = (
        Index("idx_diaries_date", "couple_id", "diary_date"),
        UniqueConstraint("couple_id", "user_id", "diary_date", name="idx_diaries_unique"),
    )

    def __repr__(self):
        return f"<Diary {self.diary_date} user{self.user_id}>"


class EmotionAnalysis(Base):
    """
    AI 情绪分析结果表
    存储 Agent 对日记的多维度情绪分析
    """
    __tablename__ = "emotion_analysis"

    id = Column(Integer, primary_key=True, index=True)
    diary_id = Column(Integer, ForeignKey("diaries.id", ondelete="CASCADE"), nullable=False)
    sentiment_score = Column(Float, comment="综合情感分数 (-1=消极, 0=中性, 1=积极)")
    joy_score = Column(Float, default=0, comment="喜悦维度")
    sadness_score = Column(Float, default=0, comment="悲伤维度")
    anger_score = Column(Float, default=0, comment="愤怒维度")
    love_score = Column(Float, default=0, comment="爱意维度")
    anxiety_score = Column(Float, default=0, comment="焦虑维度")
    keywords = Column(ARRAY(Text), comment="关键词")
    ai_insight = Column(Text, comment="AI 洞察分析")
    suggestion = Column(Text, comment="AI 改善建议")
    model_used = Column(String(50), comment="使用的模型名称")
    analyzed_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    diary = relationship("Diary", back_populates="analyses")

    def __repr__(self):
        return f"<EmotionAnalysis diary#{self.diary_id} score={self.sentiment_score}>"
