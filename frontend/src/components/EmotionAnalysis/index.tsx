import React from 'react';
import type { EmotionAnalysis } from '../../types';

interface EmotionAnalysisProps {
  analyses: EmotionAnalysis[];
}

/**
 * 📊 情绪趋势分析面板
 * 展示 AI 分析汇总
 */
const EmotionAnalysisPanel: React.FC<EmotionAnalysisProps> = ({ analyses }) => {
  if (analyses.length === 0) {
    return (
      <div className="analysis-panel-empty">
        <p>📊 暂无分析数据</p>
        <p className="text-muted">写几篇日记后，AI 将自动分析你们的情绪趋势</p>
      </div>
    );
  }

  // 计算各维度平均值
  const avgSentiment = average(analyses.map(a => a.sentiment_score || 0));

  return (
    <div className="analysis-panel">
      <h3>📊 情绪概览</h3>
      <div className="sentiment-big">
        <span className="sentiment-score" style={{
          color: avgSentiment > 2 ? '#4CAF50' : avgSentiment < -2 ? '#F44336' : '#FF9800'
        }}>
          {avgSentiment > 0 ? '+' : ''}{avgSentiment.toFixed(1)}
        </span>
        <span className="sentiment-label">综合情感分</span>
      </div>
    </div>
  );
};

const average = (arr: number[]) => {
  if (arr.length === 0) return 0;
  return arr.reduce((a, b) => a + b, 0) / arr.length;
};

export default EmotionAnalysisPanel;
