"""
AI Agent 情绪分析服务

核心功能：
1. 分析日记文本，提取情绪维度分数
2. 生成 AI 洞察和建议
3. 支持多种 LLM 模型（DeepSeek、OpenAI 等）

设计思路：
- 使用 Prompt Engineering 让 LLM 扮演"情感分析师"角色
- 返回结构化的 JSON 结果（sentiment_score + 多维度分数 + 关键词 + 建议）
"""
import json
import re
from typing import Optional, Dict, Any
from openai import OpenAI


class EmotionAgent:
    """
    情绪分析 Agent
    调用 LLM 对日记内容进行多维度情感分析
    """

    # 分析 Prompt 模板
    SYSTEM_PROMPT = """你是一位专业的心理咨询师和情感分析师。你的任务是分析情侣日记中的情绪状态。

请仔细阅读以下日记内容，从以下维度进行分析（每个维度分数范围 0-10）：

- **sentiment_score**: 综合情感分数（-10到10，负数=消极，0=中性，正数=积极）
- **joy_score**: 喜悦程度（0-10）
- **sadness_score**: 悲伤程度（0-10）
- **anger_score**: 愤怒程度（0-10）
- **love_score**: 爱意程度（0-10）
- **anxiety_score**: 焦虑程度（0-10）
- **keywords**: 提取 3-5 个情感关键词
- **ai_insight**: 对这段日记的洞察分析（50字以内）
- **suggestion**: 给对方的一个温暖建议（50字以内，要具体实用）

请严格按照以下 JSON 格式返回，不要包含任何其他文字：
{
    "sentiment_score": 6.5,
    "joy_score": 7.0,
    "sadness_score": 1.0,
    "anger_score": 0.0,
    "love_score": 8.0,
    "anxiety_score": 2.0,
    "keywords": ["开心", "约会", "电影"],
    "ai_insight": "今天的日记记录了愉快的约会时光，情绪积极向上。",
    "suggestion": "下次约会可以尝试一起做饭，创造更多共同回忆。"
}"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "deepseek-chat"
    ):
        """
        初始化 Agent
        
        Args:
            api_key: LLM API Key（不传则从环境变量读取）
            base_url: API Base URL（DeepSeek: https://api.deepseek.com）
            model: 模型名称
        """
        import os

        self.model = model
        self.client = OpenAI(
            api_key=api_key or os.getenv("DEEPSEEK_API_KEY", "sk-your-key-here"),
            base_url=base_url or os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        )

    def analyze(self, diary_content: str, user_name: str = "用户") -> Dict[str, Any]:
        """
        分析一篇日记的情感
        
        Args:
            diary_content: 日记正文
            user_name: 写日记的人的名字
            
        Returns:
            dict: 包含多维情绪分数和分析结果
        """
        user_message = f"【{user_name}的日记】\n{diary_content}"

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.7,
                max_tokens=500,
            )

            raw_result = response.choices[0].message.content

            # 提取 JSON（LLM 可能会在 JSON 外面加 markdown 代码块）
            result = self._parse_json(raw_result)
            result["model_used"] = self.model
            return result

        except Exception as e:
            # 分析失败时返回默认值
            print(f"[EmotionAgent] 分析失败: {e}")
            return {
                "sentiment_score": 0.0,
                "joy_score": 0.0,
                "sadness_score": 0.0,
                "anger_score": 0.0,
                "love_score": 0.0,
                "anxiety_score": 0.0,
                "keywords": [],
                "ai_insight": "分析暂时不可用",
                "suggestion": "分析暂时不可用",
                "model_used": self.model,
                "error": str(e),
            }

    def _parse_json(self, raw: str) -> Dict[str, Any]:
        """
        从 LLM 响应中提取 JSON
        处理 markdown 代码块包裹的情况
        """
        # 尝试直接解析
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            pass

        # 尝试提取 ```json ... ``` 中的内容
        match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        # 尝试找到 { 和 } 之间的内容
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        # 都失败了，返回默认值
        print(f"[EmotionAgent] JSON 解析失败，原始响应: {raw[:200]}")
        return {}


# 全局单例
_agent_instance: Optional[EmotionAgent] = None


def get_emotion_agent() -> EmotionAgent:
    """获取全局 EmotionAgent 实例（单例模式）"""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = EmotionAgent()
    return _agent_instance
