import React, { useState, useEffect } from 'react';
import { getCalendar } from '../../services/api';
import type { CalendarEntry, Emotion } from '../../types';

interface CalendarProps {
  year: number;
  month: number;
  onDateClick: (date: string) => void;
}

const WEEKDAYS = ['日', '一', '二', '三', '四', '五', '六'];

/**
 * 📅 月历组件
 * 显示当月每一天两个人的情绪表情
 * 点击日期 → 打开日记编辑器/查看器
 */
const Calendar: React.FC<CalendarProps> = ({ year, month, onDateClick }) => {
  const [entries, setEntries] = useState<CalendarEntry[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadCalendar();
  }, [year, month]);

  const loadCalendar = async () => {
    setLoading(true);
    try {
      const data = await getCalendar(year, month);
      setEntries(data.entries);
    } catch (err) {
      console.error('加载日历失败:', err);
    } finally {
      setLoading(false);
    }
  };

  // 生成日历网格（含前后月填充）
  const daysInMonth = new Date(year, month, 0).getDate();
  const firstDayOfWeek = new Date(year, month - 1, 1).getDay(); // 1号是周几
  const prevMonthDays = new Date(year, month - 1, 0).getDate(); // 上月天数

  const cells: (CalendarEntry | null)[] = [];

  // 前月填充
  for (let i = firstDayOfWeek - 1; i >= 0; i--) {
    const day = prevMonthDays - i;
    cells.push(null); // 灰色空白格
  }

  // 当月日期
  for (let day = 1; day <= daysInMonth; day++) {
    const dateStr = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
    const entry = entries.find(e => e.date === dateStr) || {
      date: dateStr,
      user1_emotion: null,
      user2_emotion: null,
      has_diary: false,
    };
    cells.push(entry);
  }

  // 后月填充
  while (cells.length % 7 !== 0) {
    cells.push(null);
  }

  const isToday = (dateStr: string) => {
    const today = new Date();
    return dateStr === `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`;
  };

  if (loading) return <div className="calendar-loading">加载中...</div>;

  return (
    <div className="calendar-container">
      {/* 月份标题 */}
      <div className="calendar-header">
        <h2>{year}年 {month}月</h2>
      </div>

      {/* 星期标题行 */}
      <div className="calendar-weekdays">
        {WEEKDAYS.map(w => (
          <div key={w} className="weekday-cell">{w}</div>
        ))}
      </div>

      {/* 日期网格 */}
      <div className="calendar-grid">
        {cells.map((entry, idx) => {
          if (!entry) {
            return <div key={idx} className="day-cell empty" />;
          }
          return (
            <div
              key={idx}
              className={`day-cell ${isToday(entry.date) ? 'today' : ''} ${entry.has_diary ? 'has-diary' : ''}`}
              onClick={() => onDateClick(entry.date)}
            >
              <span className="day-number">{parseInt(entry.date.split('-')[2])}</span>
              <div className="day-emotions">
                {entry.user1_emotion ? (
                  <span className="emotion-icon" style={{ background: entry.user1_emotion.color }}>
                    {entry.user1_emotion.emoji}
                  </span>
                ) : (
                  <span className="emotion-icon empty-emoji">👤</span>
                )}
                {entry.user2_emotion ? (
                  <span className="emotion-icon" style={{ background: entry.user2_emotion.color }}>
                    {entry.user2_emotion.emoji}
                  </span>
                ) : (
                  <span className="emotion-icon empty-emoji">👤</span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default Calendar;
