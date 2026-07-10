import React, { useState, useEffect } from 'react';
import { getMonthlyAnalysis } from '../../services/api';
import type { MonthlyAnalysis } from '../../types';

const MonthlySummary: React.FC = () => {
  const [data, setData] = useState<MonthlyAnalysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [year, setYear] = useState(() => new Date().getFullYear());
  const [month, setMonth] = useState(() => new Date().getMonth() + 1);

  const load = async () => {
    setLoading(true);
    setError('');
    try {
      const result = await getMonthlyAnalysis(year, month);
      setData(result);
    } catch (err: any) {
      setError(err?.response?.data?.detail || '加载失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, [year, month]);

  const prevMonth = () => {
    if (month === 1) { setYear(y => y - 1); setMonth(12); }
    else setMonth(m => m - 1);
  };
  const nextMonth = () => {
    if (month === 12) { setYear(y => y + 1); setMonth(1); }
    else setMonth(m => m + 1);
  };

  if (loading) return <div className="analysis-page"><div className="loading-spinner">🤔 正在分析...</div></div>;
  if (error) return <div className="analysis-page"><div className="error-msg">⚠️ {error}<br/><button onClick={load}>重试</button></div></div>;
  if (!data) return null;

  const scoreColor = (data.relationship_score || 0) >= 7 ? '#4CAF50' : (data.relationship_score || 0) >= 4 ? '#FF9800' : '#F44336';

  return (
    <div className="analysis-page">
      <div className="analysis-nav">
        <button onClick={prevMonth}>◀ 上月</button>
        <h2>📈 {year}年 {month}月</h2>
        <button onClick={nextMonth}>下月 ▶</button>
      </div>

      <div className="analysis-date-range">共 {data.diary_count} 篇日记</div>

      <div className="score-card">
        <span className="score-label">💕 关系温度</span>
        <span className="score-value" style={{ color: scoreColor }}>{data.relationship_score ?? '?'} / 10</span>
      </div>

      {/* 月度总览 */}
      <div className="analysis-card">
        <h3>📝 月度总览</h3>
        <p>{data.summary || '本月暂无日记'}</p>
      </div>

      {/* 情绪趋势 */}
      <div className="analysis-card">
        <h3>📈 情绪趋势</h3>
        <p>{data.emotion_trend || '暂无数据'}</p>
      </div>

      {/* 两人分别分析 */}
      <div className="dual-analysis">
        <div className="analysis-card person">
          <h3>👦 我</h3>
          <p>{data.my_analysis || '暂无'}</p>
        </div>
        <div className="analysis-card person">
          <h3>👦 TA</h3>
          <p>{data.ta_analysis || '暂无'}</p>
        </div>
      </div>

      {/* 高亮 */}
      {data.highlights && data.highlights.length > 0 && (
        <div className="analysis-card highlight">
          <h3>✨ 关系亮点 TOP{data.highlights.length}</h3>
          <ul>
            {data.highlights.map((h, i) => <li key={i}>{h}</li>)}
          </ul>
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
      {data.suggestions && data.suggestions.length > 0 && (
        <div className="analysis-card suggestions">
          <h3>💡 月度建议</h3>
          <ul>
            {data.suggestions.map((s, i) => <li key={i}>{s}</li>)}
          </ul>
        </div>
      )}
    </div>
  );
};

export default MonthlySummary;
