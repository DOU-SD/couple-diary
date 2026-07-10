// 前端类型定义

// 表情
export interface Emotion {
  id: number;
  name: string;
  emoji: string;
  category: 'positive' | 'neutral' | 'negative';
  color: string;
}

// AI 分析结果
export interface EmotionAnalysis {
  id: number;
  sentiment_score: number | null;
  joy_score: number;
  sadness_score: number;
  anger_score: number;
  love_score: number;
  anxiety_score: number;
  keywords: string[] | null;
  ai_insight: string | null;
  suggestion: string | null;
  model_used: string | null;
  analyzed_at: string | null;
}

// 日记
export interface Diary {
  id: number;
  user_id: number;
  diary_date: string;
  title: string | null;
  content: string;
  is_private: boolean;
  created_at: string | null;
  updated_at: string | null;
  emotion: Emotion | null;
  analyses: EmotionAnalysis[];
}

export interface DiaryCreate {
  user_id: number;
  emotion_id: number;
  diary_date: string;
  title?: string;
  content: string;
  is_private?: boolean;
}

// 日历
export interface CalendarEntry {
  date: string;
  user1_emotion: Emotion | null;
  user2_emotion: Emotion | null;
  has_diary: boolean;
}

export interface CalendarResponse {
  couple_id: number;
  year: number;
  month: number;
  entries: CalendarEntry[];
}

// 情侣
export interface Couple {
  id: number;
  name: string;
  user1_name: string;
  user2_name: string;
  user1_avatar: string;
  user2_avatar: string;
  created_at: string | null;
}

// ===== 新增：周/月分析 =====

export interface WeeklyAnalysis {
  couple_id: number;
  year: number;
  week: number;
  date_range: string;
  diary_count: number;
  summary: string;
  emotion_trend: string;
  highlight: string;
  concern: string;
  suggestions: string[];
  relationship_score: number;
}

export interface MonthlyAnalysis {
  couple_id: number;
  year: number;
  month: number;
  diary_count: number;
  summary: string;
  emotion_trend: string;
  my_analysis: string;
  ta_analysis: string;
  highlights: string[];
  concern: string;
  suggestions: string[];
  relationship_score: number;
}

// ===== 新增：AI 助理 =====

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface ChatResponse {
  reply: string;
  context_used: string;
  model: string;
}
