import React, { useState, useEffect } from 'react';
import { getEmotions } from '../../services/api';
import type { Emotion } from '../../types';

interface EmotionPickerProps {
  selectedId: number | null;
  onSelect: (emotion: Emotion) => void;
}

/**
 * 😊 表情选择器
 * 展示 10 个预设表情，用户选择当前心情
 */
const EmotionPicker: React.FC<EmotionPickerProps> = ({ selectedId, onSelect }) => {
  const [emotions, setEmotions] = useState<Emotion[]>([]);

  useEffect(() => {
    loadEmotions();
  }, []);

  const loadEmotions = async () => {
    try {
      const data = await getEmotions();
      setEmotions(data);
    } catch (err) {
      console.error('加载表情失败:', err);
    }
  };

  return (
    <div className="emotion-picker">
      <label className="emotion-label">今天的心情：</label>
      <div className="emotion-grid">
        {emotions.map(emo => (
          <button
            key={emo.id}
            className={`emotion-btn ${selectedId === emo.id ? 'selected' : ''}`}
            style={{
              borderColor: selectedId === emo.id ? emo.color : 'transparent',
              background: selectedId === emo.id ? `${emo.color}20` : 'transparent',
            }}
            onClick={() => onSelect(emo)}
            title={emo.name}
          >
            <span className="emotion-emoji">{emo.emoji}</span>
            <span className="emotion-name">{emo.name}</span>
          </button>
        ))}
      </div>
    </div>
  );
};

export default EmotionPicker;
