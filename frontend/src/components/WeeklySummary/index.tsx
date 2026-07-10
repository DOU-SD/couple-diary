import React, { useState, useEffect } from 'react';
import { getWeeklyAnalysis } from '../../services/api';
import type { WeeklyAnalysis } from '../../types';

const WeeklySummary: React.FC = () => {
  const [data, setData] = useState<WeeklyAnalysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [year, setYear] = useState(() => new Date().getFullYear());
  const [week, setWeek] = useState(() => {
    const now = new Date();
    const start = new Date(now.getFullYear(), 0, 1);
    const days = Math.floor((now.getTime() - start.getTime()) / (24 * 60 * 60 * 1000));
    return Math.ceil((days + start.getDay() + 1) / 7);
  });

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const result = await getWeeklyAnalysis(year, week);
      setData(result);
    } catch (err: any) {
      setError(err?.response?.data?.detail || '加载失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, [year, week]);

  const prevWeek = () => {
    if (week === 1) { setYear(y => y - 1); setWeek(52); }
    else setWeek(w => w - 1);
  };
  const nextWeek = () => {
    if (week === 52) { setYear(y => y + 1); setWeek(1); }
    else setWeek(w => w + 1);
  };

  if (loading) return <div className="analysis-page"><div className="loading-spinner">🤔 正在分析...</div></div>;
  if (error) return <div className="analysis-page"><div className="error-msg">⚠️ {error}<br/><button onClick={load}>重试</button></div></div>;
  if (!data) return null;

  const scoreColor = (data.relationship_score || 0) >= 7 ? '#4CAF50' : (data.relationship_score || 0) >= 4 ? '#FF9800' : '#F44336';

  return (
    <div className="analysis-page">
      <div className="analysis-nav">
        <button onClick={prevWeek}>◀ 上一周</button>
        <h2>📊 {year}年 第{week}周</h2>
        <button onClick={nextWeek}>下一周 ▶</button>
      </div>

      <div className="analysis-date-range">{data.date_range} · 共 {data.diary_count} 篇日记</div>

      {/* 关系温度计 */}
      <div className="score-card">
        <span className="score-label">💕 关系温度</span>
        <span className="score-value" style={{ color: scoreColor }}>{data.relationship_score ?? '?'} / 10</span>
      </div>

      {/* 总览 */}
      <div className="analysis-card">
        <h3>📝 本周总览</h3>
        <p>{data.summary || '本周暂无日记'}</p>
      </div>

      {/* 情绪趋势 */}
      <div className="analysis-card">
        <h3>📈 情绪趋势</h3>
        <p>{data.emotion_trend || '暂无数据'}</p>
      </div>

      {/* 亮点 */}
      {data.highlight && data.highlight !== '暂无' && (
        <div className="analysis-card highlight">
          <h3>✨ 本周亮点</h3>
          <p>{data.highlight}</p>
        </div>
      )}

      {/* 关注点 */}
      {data.concern && data.concern !== '无' && (
        <div className="analysis-card concern">
          <h3>⚠️ 需关注</h3>
          <p>{data.concern}</p>
        </div>
      )}

      {/* 建议 */}
      {data.suggestions && data.suggestions.length > 0 && data.suggestions[0] !== '暂无' && (
        <div className="analysis-card suggestions">
          <h3>💡 下周建议</h3>
          <ul>
            {data.suggestions.map((s, i) => <li key={i}>{s}</li>)}
          </ul>
        </div>
      )}
    </div>
  );
};

export default WeeklySummary;
