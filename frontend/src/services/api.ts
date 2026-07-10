// API 服务层 — 封装所有后端请求
import axios from 'axios';
import type { Diary, DiaryCreate, Emotion, CalendarResponse, WeeklyAnalysis, MonthlyAnalysis, ChatMessage, ChatResponse } from '../types';

const API_BASE = '/api';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 60000,  // AI 接口可能较慢，给 60 秒
  headers: { 'Content-Type': 'application/json' },
});

// ==================== 日记 ====================

export const createDiary = (data: DiaryCreate): Promise<Diary> =>
  api.post('/diaries/', data).then(r => r.data);

export const getDiaryByDate = (date: string, userId?: number): Promise<Diary[]> =>
  api.get(`/diaries/date/${date}`, { params: userId ? { user_id: userId } : {} }).then(r => r.data);

export const getDiaryById = (id: number): Promise<Diary> =>
  api.get(`/diaries/${id}`).then(r => r.data);

export const updateDiary = (id: number, data: Partial<DiaryCreate>): Promise<Diary> =>
  api.put(`/diaries/${id}`, data).then(r => r.data);

export const deleteDiary = (id: number): Promise<void> =>
  api.delete(`/diaries/${id}`);

// ==================== 日历 ====================

export const getCalendar = (year: number, month: number): Promise<CalendarResponse> =>
  api.get(`/diaries/calendar/${year}/${month}`).then(r => r.data);

// ==================== 表情 ====================

export const getEmotions = (): Promise<Emotion[]> =>
  api.get('/emotions/').then(r => r.data);

// ==================== 周/月分析 ====================

export const getWeeklyAnalysis = (year: number, week: number): Promise<WeeklyAnalysis> =>
  api.get('/analysis/weekly', { params: { year, week } }).then(r => r.data);

export const getWeeklyAnalysisCurrent = (): Promise<WeeklyAnalysis> =>
  api.get('/analysis/weekly/current').then(r => r.data);

export const getMonthlyAnalysis = (year: number, month: number): Promise<MonthlyAnalysis> =>
  api.get('/analysis/monthly', { params: { year, month } }).then(r => r.data);

export const getMonthlyAnalysisCurrent = (): Promise<MonthlyAnalysis> =>
  api.get('/analysis/monthly/current').then(r => r.data);

// ==================== AI 助理 ====================

export const chatWithAssistant = (message: string, history: ChatMessage[]): Promise<ChatResponse> =>
  api.post('/assistant/chat', { message, history }).then(r => r.data);
