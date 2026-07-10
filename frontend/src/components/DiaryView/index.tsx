import React from 'react';
import type { Diary } from '../../types';

interface DiaryViewProps {
  diary: Diary;
  userName: string;
  onClose: () => void;
  onEdit: () => void;
}

/**
 * 📖 日记查看器 — 展示日记详情和 AI 分析
 */
const DiaryView: React.FC<DiaryViewProps> = ({ diary, userName, onClose, onEdit }) => {
  const hasAI = diary.analyses && diary.analyses.length > 0;
  const analysis = hasAI ? diary.analyses[0] : null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal diary-view" onClick={e => e.stopPropagation()}>
        <div className="view-header">
          <h3>
            {diary.emotion?.emoji} {diary.diary_date} — {userName}的日记
          </h3>
          <div className="view-header-buttons">
            <button className="btn-edit" onClick={onEdit}>✏️ 编辑</button>
            <button className="close-btn" onClick={onClose}>✕</button>
          </div>
        </div>

        {diary.title && <h4 className="diary-title-display">{diary.title}</h4>}
        <p className="diary-content-display">{diary.content}</p>

        {hasAI && analysis && (
          <div className="ai-analysis-panel">
            <h4>🤖 AI 情绪分析</h4>
            <div className="score-bars">
              <ScoreBar label="😊 喜悦" value={analysis.joy_score} color="#4CAF50" />
              <ScoreBar label="😢 悲伤" value={analysis.sadness_score} color="#607D8B" />
              <ScoreBar label="😡 愤怒" value={analysis.anger_score} color="#F44336" />
              <ScoreBar label="🥰 爱意" value={analysis.love_score} color="#E91E63" />
              <ScoreBar label="😰 焦虑" value={analysis.anxiety_score} color="#FF5722" />
            </div>
            {analysis.ai_insight && (
              <div className="ai-text">
                <strong>💡 洞察：</strong>{analysis.ai_insight}
              </div>
            )}
            {analysis.suggestion && (
              <div className="ai-text">
                <strong>💌 建议：</strong>{analysis.suggestion}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

/** 分数进度条 */
const ScoreBar: React.FC<{ label: string; value: number; color: string }> = ({ label, value, color }) => (
  <div className="score-bar">
    <span className="score-label">{label}</span>
    <div className="score-track">
      <div
        className="score-fill"
        style={{ width: `${(value / 10) * 100}%`, background: color }}
      />
    </div>
    <span className="score-value">{value?.toFixed(1) || '0'}</span>
  </div>
);

export default DiaryView;
