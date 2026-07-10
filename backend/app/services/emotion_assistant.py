"""
AI 情绪助理 — 对话式情感咨询

支持：
- 自由提问（"TA 最近开心吗？""我们感情怎么样？"）
- 上下文感知（自动加载最近的日记数据）
- 给出建议和洞察
"""
import json
import re
from typing import Optional, Dict, Any, List
from datetime import date, timedelta
from openai import OpenAI
from sqlalchemy.orm import Session

from ..models import Diary, Emotion


class EmotionAssistant:
    """AI 情绪助理：对话式情感咨询"""

    SYSTEM_PROMPT = """你是"情侣情绪日记"的 AI 情感助理。你叫"小暖"，性格温暖、善解人意、专业但不刻板。

你的能力：
- 分析日记中的情绪模式和关系动态
- 给出温暖而实用的情感建议
- 发现潜在的情感问题并温和提醒
- 庆祝关系中的美好时刻

你的风格：
- 用中文对话，语气温暖亲切（可以适当使用 emoji）
- 回答简洁有用，不要长篇大论（控制在 200 字以内）
- 如果问题超出情感关系范围，礼貌地引导回正题
- 保护隐私，不泄露具体的日记原文（可以提趋势和感受）

重要信息：以下是这对情侣最近的日记摘要（按时间顺序）：
{diary_context}

请基于以上信息回答用户的问题。如果用户提到的事情不在日记里，诚实地说不知道。"""

    def __init__(self):
        import os
        from dotenv import load_dotenv
        load_dotenv()
        
        self.client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        )
        self.model = "deepseek-chat"

    def chat(
        self,
        db: Session,
        couple_id: int,
        user_message: str,
        chat_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        与 AI 助理对话
        
        Args:
            db: 数据库会话
            couple_id: 配对 ID
            user_message: 用户消息
            chat_history: 历史对话 [{"role": "user/assistant", "content": "..."}]
        
        Returns:
            {"reply": "...", "context_used": "最近X天Y篇日记"}
        """
        # 加载最近 30 天的日记作为上下文
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        
        diaries = db.query(Diary).filter(
            Diary.couple_id == couple_id,
            Diary.diary_date >= start_date,
            Diary.diary_date <= end_date
        ).order_by(Diary.diary_date, Diary.user_id).all()

        # 构建日记摘要
        if diaries:
            context_parts = []
            for d in diaries:
                user_name = "我" if d.user_id == 1 else "TA"
                emotion_str = f"{d.emotion.emoji} {d.emotion.name}" if d.emotion else "未知"
                context_parts.append(
                    f"📅 {d.diary_date} | {user_name} | {emotion_str} → {d.content[:80]}..."
                )
            diary_context = "\n".join(context_parts)
            context_used = f"最近30天 {len(diaries)} 篇日记"
        else:
            diary_context = "（暂无日记记录）"
            context_used = "无相关日记"

        # 构建系统 prompt
        system_prompt = self.SYSTEM_PROMPT.format(diary_context=diary_context)

        # 构建消息列表
        messages = [{"role": "system", "content": system_prompt}]
        
        # 添加历史对话（最近 10 轮）
        if chat_history:
            messages.extend(chat_history[-20:])  # 最多保留最近 20 条
        
        messages.append({"role": "user", "content": user_message})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=500,
            )
            reply = response.choices[0].message.content.strip()
        except Exception as e:
            reply = f"抱歉，我现在有点走神了 😅（{str(e)[:50]}）"

        return {
            "reply": reply,
            "context_used": context_used,
            "model": self.model,
        }


# 全局单例
_assistant: Optional[EmotionAssistant] = None


def get_assistant() -> EmotionAssistant:
    global _assistant
    if _assistant is None:
        _assistant = EmotionAssistant()
    return _assistant
