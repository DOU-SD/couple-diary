import React, { useState, useRef, useEffect } from 'react';
import { chatWithAssistant } from '../../services/api';
import type { ChatMessage } from '../../types';

const WELCOME_MESSAGE = "你好呀～我是小暖 💕 你的专属情感助理。可以问我任何关于你们感情的问题哦！比如：\"我们最近感情怎么样？\"、\"TA这周开心吗？\"、\"给我一些建议吧～\"";

const AIAssistant: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    { role: 'assistant', content: WELCOME_MESSAGE }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMsg: ChatMessage = { role: 'user', content: input.trim() };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      // 构建历史（不含欢迎消息）
      const history = messages.filter(m => m.content !== WELCOME_MESSAGE);
      const result = await chatWithAssistant(userMsg.content, history);
      
      const aiMsg: ChatMessage = { role: 'assistant', content: result.reply };
      setMessages(prev => [...prev, aiMsg]);
    } catch (err: any) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: '抱歉，我暂时无法回复 😅 请稍后再试...'
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="assistant-page">
      {/* 消息列表 */}
      <div className="assistant-messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`chat-bubble ${msg.role}`}>
            <span className="bubble-avatar">{msg.role === 'user' ? '👤' : '🤖'}</span>
            <div className="bubble-content">{msg.content}</div>
          </div>
        ))}
        {loading && (
          <div className="chat-bubble assistant">
            <span className="bubble-avatar">🤖</span>
            <div className="bubble-content typing">...</div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* 输入框 */}
      <div className="assistant-input-area">
        <textarea
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="输入你的问题...（Enter 发送）"
          rows={2}
          disabled={loading}
        />
        <button onClick={handleSend} disabled={loading || !input.trim()}>
          {loading ? '⏳' : '📨'}
        </button>
      </div>
    </div>
  );
};

export default AIAssistant;
