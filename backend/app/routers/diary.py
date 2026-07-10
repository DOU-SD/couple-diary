"""
日记相关 API 路由
- 创建日记（写日记）
- 查看日记（按日期/按ID）
- 更新/删除日记
- 日历视图（按月查询两个人的表情）
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import date, timedelta
from calendar import monthrange
from typing import List, Optional

from ..database import get_db
from ..models import Diary, Emotion, Couple, EmotionAnalysis
from ..schemas import (
    DiaryCreate, DiaryUpdate, DiaryOut,
    CalendarResponse, CalendarEntry, EmotionOut
)

router = APIRouter(prefix="/api/diaries", tags=["日记"])


def get_or_create_couple(db: Session) -> Couple:
    """获取或创建默认配对"""
    couple = db.query(Couple).first()
    if not couple:
        couple = Couple(name="我们的日记", user1_name="我", user2_name="TA")
        db.add(couple)
        db.commit()
        db.refresh(couple)
    return couple


@router.post("/", response_model=DiaryOut, status_code=201)
def create_diary(diary_data: DiaryCreate, db: Session = Depends(get_db)):
    """
    写一篇新日记
    
    - 每人每天只能写一篇（同日期同user_id会返回409冲突）
    - 创建后会自动触发 AI 情绪分析
    """
    couple = get_or_create_couple(db)

    # 检查：同一天同一个人是否已有日记
    existing = db.query(Diary).filter(
        and_(
            Diary.couple_id == couple.id,
            Diary.user_id == diary_data.user_id,
            Diary.diary_date == diary_data.diary_date
        )
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"用户{diary_data.user_id}在 {diary_data.diary_date} 已经写过日记了，请用 PUT 更新"
        )

    # 验证表情是否存在
    emotion = db.query(Emotion).filter(Emotion.id == diary_data.emotion_id).first()
    if not emotion:
        raise HTTPException(status_code=404, detail="表情不存在")

    # 创建日记
    diary = Diary(
        couple_id=couple.id,
        user_id=diary_data.user_id,
        emotion_id=diary_data.emotion_id,
        diary_date=diary_data.diary_date,
        title=diary_data.title,
        content=diary_data.content,
        is_private=diary_data.is_private,
    )
    db.add(diary)
    db.commit()
    db.refresh(diary)

    # 异步触发 AI 情绪分析
    try:
        from ..services.emotion_agent import get_emotion_agent
        agent = get_emotion_agent()
        user_name = "我" if diary.user_id == 1 else "TA"
        result = agent.analyze(diary.content, user_name=user_name)
        
        analysis = EmotionAnalysis(
            diary_id=diary.id,
            sentiment_score=result.get("sentiment_score", 0),
            joy_score=result.get("joy_score", 0),
            sadness_score=result.get("sadness_score", 0),
            anger_score=result.get("anger_score", 0),
            love_score=result.get("love_score", 0),
            anxiety_score=result.get("anxiety_score", 0),
            keywords=result.get("keywords", []),
            ai_insight=result.get("ai_insight"),
            suggestion=result.get("suggestion"),
            model_used=result.get("model_used", agent.model),
        )
        db.add(analysis)
        db.commit()
        db.refresh(diary)
        print(f"✅ AI 分析完成: diary#{diary.id} sentiment={result.get('sentiment_score')}")
    except Exception as e:
        print(f"⚠️ AI 分析失败（日记已保存）: {e}")

    return diary


@router.get("/{diary_id}", response_model=DiaryOut)
def get_diary(diary_id: int, db: Session = Depends(get_db)):
    """根据 ID 查看一篇日记的详情（含 AI 分析结果）"""
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        raise HTTPException(status_code=404, detail="日记不存在")
    return diary


@router.get("/date/{diary_date}", response_model=List[DiaryOut])
def get_diary_by_date(
    diary_date: date,
    user_id: Optional[int] = Query(None, ge=1, le=2),
    db: Session = Depends(get_db)
):
    """
    按日期查看日记
    - 不传 user_id：返回当天两个人的日记
    - 传 user_id：只返回那个人的日记
    """
    couple = get_or_create_couple(db)
    conditions = [
        Diary.couple_id == couple.id,
        Diary.diary_date == diary_date
    ]
    if user_id is not None:
        conditions.append(Diary.user_id == user_id)

    diaries = db.query(Diary).filter(and_(*conditions)).all()
    return diaries


@router.put("/{diary_id}", response_model=DiaryOut)
def update_diary(diary_id: int, diary_data: DiaryUpdate, db: Session = Depends(get_db)):
    """更新日记（修改内容或换表情）"""
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        raise HTTPException(status_code=404, detail="日记不存在")

    # 只更新传入的字段
    update_data = diary_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(diary, field, value)

    db.commit()
    db.refresh(diary)
    return diary


@router.delete("/{diary_id}", status_code=204)
def delete_diary(diary_id: int, db: Session = Depends(get_db)):
    """删除一篇日记（级联删除关联的 AI 分析）"""
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        raise HTTPException(status_code=404, detail="日记不存在")
    db.delete(diary)
    db.commit()
    return None


@router.get("/calendar/{year}/{month}", response_model=CalendarResponse)
def get_calendar(year: int, month: int, db: Session = Depends(get_db)):
    """
    🗓️ 日历视图 — 获取某个月每天的双方表情
    
    返回该月每一天的：
    - 用户1选的表情
    - 用户2选的表情
    - 是否已写日记
    """
    couple = get_or_create_couple(db)

    # 计算当月第一天和最后一天
    first_day = date(year, month, 1)
    _, last_day_num = monthrange(year, month)
    last_day = date(year, month, last_day_num)

    # 一次查询当月所有日记
    diaries = db.query(Diary).filter(
        and_(
            Diary.couple_id == couple.id,
            Diary.diary_date >= first_day,
            Diary.diary_date <= last_day
        )
    ).all()

    # 按日期组织数据
    diary_map: dict = {}  # {date: {user_id: Diary}}
    for d in diaries:
        if d.diary_date not in diary_map:
            diary_map[d.diary_date] = {}
        diary_map[d.diary_date][d.user_id] = d

    # 构建每一天的条目
    entries = []
    for day in range(1, last_day_num + 1):
        current_date = date(year, month, day)
        day_diaries = diary_map.get(current_date, {})

        user1_diary = day_diaries.get(1)
        user2_diary = day_diaries.get(2)

        entries.append(CalendarEntry(
            date=current_date,
            user1_emotion=EmotionOut.model_validate(user1_diary.emotion) if user1_diary and user1_diary.emotion else None,
            user2_emotion=EmotionOut.model_validate(user2_diary.emotion) if user2_diary and user2_diary.emotion else None,
            has_diary=len(day_diaries) > 0,
        ))

    return CalendarResponse(
        couple_id=couple.id,
        year=year,
        month=month,
        entries=entries,
    )
