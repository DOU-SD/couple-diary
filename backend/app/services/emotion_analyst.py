"""
AI 情绪分析师 — 周总结 / 月总结

核心功能：
1. 汇总指定时间范围内两人的日记
2. 调用 DeepSeek 分析情绪趋势、关系状态
3. 生成结构化报告（趋势、亮点、建议）
"""
import json
import re
from typing import Optional, Dict, Any, List
from datetime import date, timedelta
from openai import OpenAI
from sqlalchemy.orm import Session
from sqlalchemy import and_

from ..models import Diary, Emotion, Couple, EmotionAnalysis


class EmotionAnalyst:
    """情绪分析师：周报/月报生成"""

    WEEKLY_PROMPT = """你是一位专业的情感关系分析师。下面是一对情侣在过去一周内的日记记录。
请从以下角度分析他们的情感状态和关系质量：

1. **本周情绪概览**：用 2-3 句话总结本周两人的整体情绪状态
2. **情绪曲线**：分析这周的情绪变化趋势（上升/下降/波动）
3. **值得关注的亮点**：本周最温暖/最特别的一件事
4. **潜在问题**：如果有任何需要关注的情感信号，请指出（没有就说"无"）
5. **下周建议**：给对方 2 条具体可行的改善建议
6. **💕 关系温度**：从 0-10 打分，描述两人本周的关系亲密度

请严格按照以下 JSON 格式返回，不要包含任何其他文字：
{
    "summary": "本周两人情绪整体...",
    "emotion_trend": "情绪呈上升趋势...",
    "highlight": "最温暖的一件事...",
    "concern": "无",
    "suggestions": ["建议1", "建议2"],
    "relationship_score": 8.5
}"""

    MONTHLY_PROMPT = """你是一位专业的情感关系分析师。下面是一对情侣在过去一个月内的日记记录。
请从以下角度进行全面分析：

1. **月度情绪总览**：用 3-4 句话总结本月两人的整体情感状态
2. **情绪趋势图**：描述这个月的情绪变化（分上旬/中旬/下旬）
3. **对方分析**：分别分析"我"和"TA"这个月的情绪特点
4. **关系亮点 TOP3**：本月最温暖的 3 个时刻
5. **需关注的信号**：如果有任何需要警惕的情感信号（没有就说"无"）
6. **月度建议**：针对下个月，给对方 3 条具体的改善建议
7. **💕 关系温度**：从 0-10 打分

请严格按照以下 JSON 格式返回，不要包含任何其他文字：
{
    "summary": "本月两人情绪...",
    "emotion_trend": "上旬...中旬...下旬...",
    "my_analysis": "我本月情绪特点...",
    "ta_analysis": "TA本月情绪特点...",
    "highlights": ["亮点1", "亮点2", "亮点3"],
    "concern": "无",
    "suggestions": ["建议1", "建议2", "建议3"],
    "relationship_score": 8.5
}"""

    def __init__(self):
        import os
        from dotenv import load_dotenv
        load_dotenv()
        
        self.client = OpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        )
        self.model = "deepseek-chat"

    def analyze_week(self, db: Session, couple_id: int, start_date: date, end_date: date) -> Dict[str, Any]:
        """分析一周的日记"""
        diaries_data = self._load_diaries(db, couple_id, start_date, end_date)
        
        if not diaries_data:
            return {
                "summary": "本周还没有写日记哦～",
                "emotion_trend": "暂无数据",
                "highlight": "暂无",
                "concern": "无",
                "suggestions": ["和TA一起开始记录情绪吧！"],
                "relationship_score": 0,
                "diary_count": 0,
                "date_range": f"{start_date} ~ {end_date}"
            }

        user_message = self._format_diary_prompt(diaries_data, "week")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.WEEKLY_PROMPT},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.7,
                max_tokens=800,
            )
            result = self._parse_json(response.choices[0].message.content)
        except Exception as e:
            result = self._fallback_report("周", str(e))

        result["diary_count"] = len(diaries_data)
        result["date_range"] = f"{start_date} ~ {end_date}"
        return result

    def analyze_month(self, db: Session, couple_id: int, year: int, month: int) -> Dict[str, Any]:
        """分析一个月的日记"""
        from calendar import monthrange
        
        start_date = date(year, month, 1)
        _, last_day = monthrange(year, month)
        end_date = date(year, month, last_day)

        diaries_data = self._load_diaries(db, couple_id, start_date, end_date)
        
        if not diaries_data:
            return {
                "summary": "本月还没有写日记",
                "emotion_trend": "暂无数据",
                "my_analysis": "暂无",
                "ta_analysis": "暂无",
                "highlights": [],
                "concern": "无",
                "suggestions": ["坚持每天记录情绪是个好习惯！"],
                "relationship_score": 0,
                "diary_count": 0,
                "month": f"{year}年{month}月"
            }

        user_message = self._format_diary_prompt(diaries_data, "month")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.MONTHLY_PROMPT},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.7,
                max_tokens=1200,
            )
            result = self._parse_json(response.choices[0].message.content)
        except Exception as e:
            result = self._fallback_report("月", str(e))

        result["diary_count"] = len(diaries_data)
        result["month"] = f"{year}年{month}月"
        return result

    def _load_diaries(self, db: Session, couple_id: int, start_date: date, end_date: date) -> List[dict]:
        """加载时间范围内的日记"""
        diaries = db.query(Diary).filter(
            and_(
                Diary.couple_id == couple_id,
                Diary.diary_date >= start_date,
                Diary.diary_date <= end_date
            )
        ).order_by(Diary.diary_date, Diary.user_id).all()

        result = []
        for d in diaries:
            item = {
                "date": str(d.diary_date),
                "user": "我" if d.user_id == 1 else "TA",
                "emotion": d.emotion.emoji + " " + d.emotion.name if d.emotion else "未知",
                "title": d.title or "无标题",
                "content": d.content,
            }
            # 如果有 AI 逐篇分析，也带上
            if d.analyses:
                a = d.analyses[0]
                item["ai_scores"] = {
                    "sentiment": a.sentiment_score,
                    "joy": a.joy_score,
                    "love": a.love_score,
                    "anxiety": a.anxiety_score,
                }
            result.append(item)
        return result

    def _format_diary_prompt(self, diaries: List[dict], period: str) -> str:
        """将日记列表格式化为 prompt"""
        parts = [f"以下是情侣在这个{period}内的日记记录：\n"]
        for d in diaries:
            parts.append(f"---")
            parts.append(f"📅 {d['date']} | 👤 {d['user']} | {d['emotion']}")
            parts.append(f"标题：{d['title']}")
            parts.append(f"内容：{d['content']}")
            if "ai_scores" in d:
                s = d["ai_scores"]
                parts.append(f"[情感分: {s.get('sentiment')}, 喜悦: {s.get('joy')}, 爱意: {s.get('love')}, 焦虑: {s.get('anxiety')}]")
        return "\n".join(parts)

    def _parse_json(self, raw: str) -> Dict[str, Any]:
        """从 LLM 响应中提取 JSON"""
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass
        match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        return {}

    def _fallback_report(self, period: str, error: str) -> Dict[str, Any]:
        """分析失败时的默认报告"""
        return {
            "summary": f"AI 分析暂时不可用（{error[:50]}）",
            "emotion_trend": "分析中...",
            "relationship_score": 0,
        }


# 全局单例
_analyst: Optional[EmotionAnalyst] = None


def get_analyst() -> EmotionAnalyst:
    global _analyst
    if _analyst is None:
        _analyst = EmotionAnalyst()
    return _analyst
