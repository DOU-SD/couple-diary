import React, { useState } from 'react';
import Calendar from './components/Calendar';
import DiaryEditor from './components/DiaryEditor';
import DiaryView from './components/DiaryView';
import WeeklySummary from './components/WeeklySummary';
import MonthlySummary from './components/MonthlySummary';
import AIAssistant from './components/AIAssistant';
import { getDiaryByDate } from './services/api';
import type { Diary } from './types';
import './App.css';

type Tab = 'calendar' | 'weekly' | 'monthly' | 'assistant';

const TABS: { key: Tab; icon: string; label: string }[] = [
  { key: 'calendar', icon: '📅', label: '日历' },
  { key: 'weekly', icon: '📊', label: '周总结' },
  { key: 'monthly', icon: '📈', label: '月总结' },
  { key: 'assistant', icon: '💬', label: 'AI 助理' },
];

const App: React.FC = () => {
  const now = new Date();
  const [year, setYear] = useState(now.getFullYear());
  const [month, setMonth] = useState(now.getMonth() + 1);
  const [activeTab, setActiveTab] = useState<Tab>('calendar');

  // 弹窗状态
  const [selectedDate, setSelectedDate] = useState<string | null>(null);
  const [editingUserId, setEditingUserId] = useState<number | null>(null);
  const [viewingDiaries, setViewingDiaries] = useState<Diary[] | null>(null);

  // 月份切换
  const prevMonth = () => {
    if (month === 1) { setYear(y => y - 1); setMonth(12); }
    else setMonth(m => m - 1);
  };
  const nextMonth = () => {
    if (month === 12) { setYear(y => y + 1); setMonth(1); }
    else setMonth(m => m + 1);
  };
  const goToday = () => {
    const t = new Date();
    setYear(t.getFullYear());
    setMonth(t.getMonth() + 1);
  };

  // 点击日历日期
  const handleDateClick = async (date: string) => {
    try {
      const diaries = await getDiaryByDate(date);
      setSelectedDate(date);
      setViewingDiaries(diaries);
      setEditingUserId(null);
    } catch (err) {
      console.error('加载日记失败:', err);
    }
  };

  const closeModal = () => {
    setSelectedDate(null);
    setEditingUserId(null);
    setViewingDiaries(null);
  };

  const handleSaved = () => {
    if (selectedDate) {
      getDiaryByDate(selectedDate).then(diaries => {
        setViewingDiaries(diaries);
        setEditingUserId(null);
      });
    }
  };

  return (
    <div className="app">
      {/* 顶部导航 */}
      <header className="app-header">
        <h1>💕 情侣情绪日记</h1>
        
        {/* 月份导航（仅日历页显示） */}
        {activeTab === 'calendar' && (
          <div className="month-nav">
            <button onClick={prevMonth}>◀</button>
            <span className="month-display">{year}年 {month}月</span>
            <button onClick={nextMonth}>▶</button>
            <button className="btn-today" onClick={goToday}>今天</button>
          </div>
        )}
      </header>

      {/* 标签页导航 */}
      <nav className="tab-nav">
        {TABS.map(tab => (
          <button
            key={tab.key}
            className={`tab-btn ${activeTab === tab.key ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.key)}
          >
            <span className="tab-icon">{tab.icon}</span>
            <span className="tab-label">{tab.label}</span>
          </button>
        ))}
      </nav>

      {/* 主体内容 */}
      <main className="app-main">
        {activeTab === 'calendar' && (
          <Calendar year={year} month={month} onDateClick={handleDateClick} />
        )}
        {activeTab === 'weekly' && <WeeklySummary />}
        {activeTab === 'monthly' && <MonthlySummary />}
        {activeTab === 'assistant' && <AIAssistant />}
      </main>

      {/* ======== 弹窗区域 ======== */}

      {/* 查看/选择写日记 */}
      {selectedDate && editingUserId === null && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal user-select" onClick={e => e.stopPropagation()}>
            <h3>📅 {selectedDate}</h3>

            {/* 已有日记 */}
            {viewingDiaries && viewingDiaries.length > 0 && (
              <div className="existing-diaries">
                {viewingDiaries.map(d => (
                  <div key={d.id} className="existing-diary-row">
                    <button
                      className="btn-view-existing"
                      onClick={() => setEditingUserId(d.user_id)}
                    >
                      {d.emotion?.emoji} {d.user_id === 1 ? '我' : 'TA'} — 点击查看/编辑
                    </button>
                  </div>
                ))}
              </div>
            )}

            {/* 选谁写日记（如果两人都还没写或只有一人写了） */}
            {(!viewingDiaries || viewingDiaries.length < 2) && (
              <>
                <p>{viewingDiaries && viewingDiaries.length > 0 ? '另一方还没写：' : '选择写日记的人：'}</p>
                <div className="user-select-buttons">
                  {(!viewingDiaries || !viewingDiaries.find(d => d.user_id === 1)) && (
                    <button className="btn-user" onClick={() => setEditingUserId(1)}>👦 我</button>
                  )}
                  {(!viewingDiaries || !viewingDiaries.find(d => d.user_id === 2)) && (
                    <button className="btn-user" onClick={() => setEditingUserId(2)}>👦 TA</button>
                  )}
                </div>
              </>
            )}

            <button className="btn-cancel" onClick={closeModal}>关闭</button>
          </div>
        </div>
      )}

      {/* 编辑日记 */}
      {selectedDate && editingUserId !== null && (
        <DiaryEditor
          date={selectedDate}
          userId={editingUserId}
          userName={editingUserId === 1 ? '我' : 'TA'}
          onClose={closeModal}
          onSaved={handleSaved}
        />
      )}
    </div>
  );
};

export default App;
