import React, { useState, useEffect } from 'react';
import { createDiary, updateDiary, getDiaryByDate } from '../../services/api';
import type { Diary, Emotion, DiaryCreate } from '../../types';
import EmotionPicker from '../EmotionPicker';

interface DiaryEditorProps {
  date: string;              // YYYY-MM-DD
  userId: number;            // 1=我, 2=TA
  userName: string;
  onClose: () => void;
  onSaved: () => void;
}

/**
 * ✍️ 日记编辑器/查看器
 * 如果当天已有日记 → 查看模式
 * 如果当天没日记 → 编辑模式
 */
const DiaryEditor: React.FC<DiaryEditorProps> = ({ date, userId, userName, onClose, onSaved }) => {
  const [existingDiary, setExistingDiary] = useState<Diary | null>(null);
  const [content, setContent] = useState('');
  const [title, setTitle] = useState('');
  const [selectedEmotion, setSelectedEmotion] = useState<Emotion | null>(null);
  const [isPrivate, setIsPrivate] = useState(false);
  const [saving, setSaving] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadExistingDiary();
  }, [date, userId]);

  const loadExistingDiary = async () => {
    setLoading(true);
    try {
      const diaries = await getDiaryByDate(date, userId);
      if (diaries.length > 0) {
        const d = diaries[0];
        setExistingDiary(d);
        setContent(d.content);
        setTitle(d.title || '');
        setSelectedEmotion(d.emotion);
        setIsPrivate(d.is_private);
      }
    } catch (err) {
      console.error('加载日记失败:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    if (!content.trim()) {
      alert('请输入日记内容');
      return;
    }
    if (!selectedEmotion) {
      alert('请选择今天的心情');
      return;
    }

    setSaving(true);
    try {
      if (existingDiary) {
        // 更新已有日记
        await updateDiary(existingDiary.id, {
          content,
          title: title || undefined,
          emotion_id: selectedEmotion.id,
          is_private: isPrivate,
        });
      } else {
        // 创建新日记
        await createDiary({
          user_id: userId,
          diary_date: date,
          content,
          title: title || undefined,
          emotion_id: selectedEmotion.id,
          is_private: isPrivate,
        });
      }
      onSaved();
      onClose();
    } catch (err: any) {
      alert(err?.response?.data?.detail || '保存失败');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <div className="modal-overlay"><div className="modal">加载中...</div></div>;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal diary-editor" onClick={e => e.stopPropagation()}>
        {/* 头部 */}
        <div className="editor-header">
          <h3>
            📅 {date} — {userName}的日记
            {existingDiary && <span className="edit-badge">✏️ 编辑</span>}
          </h3>
          <button className="close-btn" onClick={onClose}>✕</button>
        </div>

        {/* 表情选择 */}
        <EmotionPicker
          selectedId={selectedEmotion?.id || null}
          onSelect={setSelectedEmotion}
        />

        {/* 标题 */}
        <input
          className="diary-title-input"
          type="text"
          placeholder="日记标题（可选）"
          value={title}
          onChange={e => setTitle(e.target.value)}
        />

        {/* 正文 */}
        <textarea
          className="diary-content-input"
          placeholder="今天发生了什么？写下你的感受..."
          value={content}
          onChange={e => setContent(e.target.value)}
          rows={8}
        />

        {/* 底部操作 */}
        <div className="editor-footer">
          <label className="private-toggle">
            <input
              type="checkbox"
              checked={isPrivate}
              onChange={e => setIsPrivate(e.target.checked)}
            />
            🔒 仅自己可见
          </label>
          <div className="footer-buttons">
            <button className="btn-cancel" onClick={onClose}>取消</button>
            <button className="btn-save" onClick={handleSave} disabled={saving}>
              {saving ? '保存中...' : '💾 保存日记'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DiaryEditor;
