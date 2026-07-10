"""
情侣情绪日记 — Databricks 数据分析脚本

功能：
1. 从 PostgreSQL 拉取日记数据
2. 生成情绪趋势分析报告
3. 可视化展示（matplotlib 图表）

在 Databricks Notebook 中运行此脚本，或作为 Databricks Job 定期执行。

使用前提：
- 在 Databricks 集群中安装 psycopg2-binary
- 配置 PostgreSQL 连接信息（通过 Databricks Secrets）
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import numpy as np

# =============================================
# 配置区域
# =============================================
# 从 Databricks Secrets 读取敏感信息（生产环境）
DB_CONFIG = {
    "host": os.getenv("PG_HOST", "your-postgres-host"),
    "port": os.getenv("PG_PORT", "5432"),
    "database": os.getenv("PG_DATABASE", "couple_diary"),
    "user": os.getenv("PG_USER", "postgres"),
    "password": os.getenv("PG_PASSWORD", "couple_diary_2024"),
}


def get_connection():
    """获取 PostgreSQL 连接"""
    import psycopg2
    return psycopg2.connect(**DB_CONFIG)


def load_diary_data(days: int = 90) -> pd.DataFrame:
    """
    从数据库加载最近 N 天的日记数据
    
    Returns:
        DataFrame 包含：diary_date, user_id, emotion_name, emoji,
                       sentiment_score, joy_score, sadness_score, ...
    """
    query = f"""
    SELECT 
        d.diary_date,
        d.user_id,
        d.content,
        e.name AS emotion_name,
        e.emoji,
        e.category AS emotion_category,
        ea.sentiment_score,
        ea.joy_score,
        ea.sadness_score,
        ea.anger_score,
        ea.love_score,
        ea.anxiety_score,
        ea.keywords,
        ea.ai_insight,
        ea.suggestion
    FROM diaries d
    LEFT JOIN emotions e ON d.emotion_id = e.id
    LEFT JOIN emotion_analysis ea ON d.id = ea.diary_id
    WHERE d.diary_date >= CURRENT_DATE - INTERVAL '{days} days'
    ORDER BY d.diary_date, d.user_id
    """
    
    conn = get_connection()
    df = pd.read_sql(query, conn)
    conn.close()
    return df


def generate_emotion_timeline(df: pd.DataFrame, output_path: str = None):
    """
    生成情绪时间线图
    
    展示两个人每日的 sentiment_score 变化趋势
    """
    fig, axes = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
    fig.suptitle("💕 情侣情绪时间线 — 最近趋势", fontsize=16, fontweight='bold')
    
    colors = ['#E91E63', '#2196F3']  # 粉色(用户1), 蓝色(用户2)
    labels = ['我', 'TA']
    
    for user_id in [1, 2]:
        ax = axes[user_id - 1]
        user_data = df[df['user_id'] == user_id].copy()
        
        if len(user_data) == 0:
            ax.text(0.5, 0.5, '暂无数据', transform=ax.transAxes, ha='center', va='center')
            continue
            
        user_data = user_data.sort_values('diary_date')
        
        # 绘制折线图
        ax.plot(
            user_data['diary_date'],
            user_data['sentiment_score'],
            color=colors[user_id - 1],
            marker='o',
            linewidth=2,
            markersize=8,
            label=labels[user_id - 1]
        )
        
        # 添加 emoji 标注
        for _, row in user_data.iterrows():
            if pd.notna(row['sentiment_score']) and pd.notna(row['emoji']):
                ax.annotate(
                    row['emoji'],
                    (row['diary_date'], row['sentiment_score']),
                    textcoords="offset points",
                    xytext=(0, 10),
                    ha='center',
                    fontsize=14
                )
        
        ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        ax.set_ylabel('情感分数', fontsize=12)
        ax.set_title(f'{labels[user_id-1]}的情绪变化', fontsize=13, color=colors[user_id-1])
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3)
        ax.set_ylim(-10, 10)
    
    axes[1].set_xlabel('日期', fontsize=12)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"📊 图表已保存: {output_path}")
    else:
        plt.show()
    
    return fig


def generate_emotion_radar(df: pd.DataFrame, output_path: str = None):
    """
    生成情绪雷达图
    
    展示两个人各情绪维度的平均分数对比
    """
    dimensions = ['joy_score', 'sadness_score', 'anger_score', 'love_score', 'anxiety_score']
    dim_labels = ['喜悦', '悲伤', '愤怒', '爱意', '焦虑']
    colors = ['#E91E63', '#2196F3']
    
    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    fig.suptitle("🎯 情绪维度雷达图 — 平均对比", fontsize=16, fontweight='bold')
    
    angles = np.linspace(0, 2 * np.pi, len(dimensions), endpoint=False).tolist()
    angles += angles[:1]  # 闭合
    
    for idx, user_id in enumerate([1, 2]):
        user_data = df[df['user_id'] == user_id]
        if len(user_data) == 0:
            continue
            
        values = [user_data[dim].mean() for dim in dimensions]
        values += values[:1]  # 闭合
        
        ax.fill(angles, values, alpha=0.25, color=colors[idx])
        ax.plot(angles, values, 'o-', linewidth=2, color=colors[idx], label=['我', 'TA'][idx])
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(dim_labels, fontsize=12)
    ax.set_ylim(0, 10)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1))
    ax.grid(True)
    
    plt.tight_layout()
    
    if output_path:
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"📊 雷达图已保存: {output_path}")
    else:
        plt.show()
    
    return fig


def generate_weekly_report(df: pd.DataFrame) -> dict:
    """
    生成周度情绪报告
    
    Returns:
        dict: 包含本周情绪总结、关键词云、相处建议等
    """
    # 筛选最近一周
    week_ago = datetime.now().date() - timedelta(days=7)
    recent = df[df['diary_date'] >= week_ago]
    
    if len(recent) == 0:
        return {"message": "最近一周暂无数据"}
    
    report = {
        "period": f"{week_ago} ~ {datetime.now().date()}",
        "total_diaries": len(recent),
        "user1": generate_user_summary(recent, 1),
        "user2": generate_user_summary(recent, 2),
    }
    
    return report


def generate_user_summary(df: pd.DataFrame, user_id: int) -> dict:
    """生成单个用户的情绪摘要"""
    user_data = df[df['user_id'] == user_id]
    if len(user_data) == 0:
        return {"diary_count": 0}
    
    return {
        "diary_count": len(user_data),
        "avg_sentiment": round(user_data['sentiment_score'].mean(), 2),
        "dominant_emotion": user_data['emotion_name'].mode().iloc[0] if len(user_data['emotion_name'].mode()) > 0 else "未知",
        "top_keywords": get_top_keywords(user_data),
    }


def get_top_keywords(df: pd.DataFrame, top_n: int = 5) -> list:
    """提取最高频的关键词"""
    all_keywords = []
    for kw_list in df['keywords'].dropna():
        if isinstance(kw_list, list):
            all_keywords.extend(kw_list)
        elif isinstance(kw_list, str):
            # 处理字符串格式的关键词列表
            import ast
            try:
                all_keywords.extend(ast.literal_eval(kw_list))
            except:
                pass
    
    from collections import Counter
    return [kw for kw, _ in Counter(all_keywords).most_common(top_n)]


# =============================================
# 主入口 — 在 Databricks Notebook 中运行
# =============================================
if __name__ == "__main__":
    import sys
    
    # 检查是否有 psycopg2
    try:
        import psycopg2
    except ImportError:
        print("❌ 请先安装 psycopg2-binary: pip install psycopg2-binary")
        sys.exit(1)
    
    print("📊 正在加载数据...")
    df = load_diary_data(days=90)
    print(f"✅ 加载了 {len(df)} 条记录")
    print(f"   日期范围: {df['diary_date'].min()} ~ {df['diary_date'].max()}")
    
    # 生成图表
    print("\n📈 生成情绪时间线...")
    generate_emotion_timeline(df)
    
    print("\n🎯 生成情绪雷达图...")
    generate_emotion_radar(df)
    
    print("\n📋 生成周度报告...")
    report = generate_weekly_report(df)
    print(report)
