-- 情侣情绪日记 - 数据库初始化脚本
-- 这个文件会在 PostgreSQL 容器首次启动时自动执行

-- ========================================
-- 1. 表情枚举表 (emotions)
-- ========================================
CREATE TABLE IF NOT EXISTS emotions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,    -- 如: happy, sad, angry, loving
    emoji VARCHAR(10) NOT NULL,          -- 如: 😊 😢 😡 🥰
    category VARCHAR(20) NOT NULL,       -- positive / neutral / negative
    color VARCHAR(7) NOT NULL            -- 日历显示颜色
);

-- 预设表情
INSERT INTO emotions (name, emoji, category, color) VALUES
    ('开心',   '😊', 'positive', '#4CAF50'),
    ('幸福',   '🥰', 'positive', '#E91E63'),
    ('期待',   '🤩', 'positive', '#FF9800'),
    ('平静',   '😌', 'neutral',  '#2196F3'),
    ('疲惫',   '😫', 'negative', '#9E9E9E'),
    ('难过',   '😢', 'negative', '#607D8B'),
    ('生气',   '😡', 'negative', '#F44336'),
    ('焦虑',   '😰', 'negative', '#FF5722'),
    ('感恩',   '🙏', 'positive', '#8BC34A'),
    ('委屈',   '🥺', 'negative', '#795548');

-- ========================================
-- 2. 情侣配对表 (couples)
-- ========================================
CREATE TABLE IF NOT EXISTS couples (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,                  -- 配对名称，如 "小明&小红"
    user1_name VARCHAR(50) NOT NULL DEFAULT 'TA',  -- 用户1昵称
    user2_name VARCHAR(50) NOT NULL DEFAULT 'TA',  -- 用户2昵称
    user1_avatar VARCHAR(10) DEFAULT '👦',        -- 用户1头像
    user2_avatar VARCHAR(10) DEFAULT '👦',        -- 用户2头像
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 默认创建一个配对
INSERT INTO couples (name, user1_name, user2_name) 
VALUES ('我们的日记', '我', 'TA');

-- ========================================
-- 3. 日记表 (diaries)
-- ========================================
CREATE TABLE IF NOT EXISTS diaries (
    id SERIAL PRIMARY KEY,
    couple_id INTEGER NOT NULL REFERENCES couples(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL CHECK (user_id IN (1, 2)),  -- 1=用户1, 2=用户2
    emotion_id INTEGER REFERENCES emotions(id),
    diary_date DATE NOT NULL,
    title VARCHAR(200),
    content TEXT NOT NULL,
    is_private BOOLEAN DEFAULT FALSE,           -- 是否仅自己可见
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 索引：按日期和配对快速查询
CREATE INDEX idx_diaries_date ON diaries(couple_id, diary_date);
-- 唯一约束：同一对情侣同一用户同一天只能写一篇日记
CREATE UNIQUE INDEX idx_diaries_unique ON diaries(couple_id, user_id, diary_date);

-- ========================================
-- 4. AI 情绪分析表 (emotion_analysis)
-- ========================================
CREATE TABLE IF NOT EXISTS emotion_analysis (
    id SERIAL PRIMARY KEY,
    diary_id INTEGER NOT NULL REFERENCES diaries(id) ON DELETE CASCADE,
    sentiment_score FLOAT,                       -- 综合情感分数 (-1 到 1)
    joy_score FLOAT DEFAULT 0,                   -- 喜悦维度
    sadness_score FLOAT DEFAULT 0,               -- 悲伤维度
    anger_score FLOAT DEFAULT 0,                 -- 愤怒维度
    love_score FLOAT DEFAULT 0,                  -- 爱意维度
    anxiety_score FLOAT DEFAULT 0,               -- 焦虑维度
    keywords TEXT[],                             -- 关键词提取
    ai_insight TEXT,                             -- AI 洞察
    suggestion TEXT,                             -- AI 建议
    model_used VARCHAR(50),                      -- 使用的模型
    analyzed_at TIMESTAMPTZ DEFAULT NOW()
);
