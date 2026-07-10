"""
周总结 / 月总结 API
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date, timedelta
from calendar import monthrange
from typing import Optional

from ..database import get_db
from ..models import Couple
from ..services.emotion_analyst import get_analyst

router = APIRouter(prefix="/api/analysis", tags=["情绪分析"])


def _get_couple(db: Session) -> Couple:
    couple = db.query(Couple).first()
    if not couple:
        couple = Couple(name="我们的日记", user1_name="我", user2_name="TA")
        db.add(couple)
        db.commit()
        db.refresh(couple)
    return couple


@router.get("/weekly")
def weekly_analysis(
    year: int = Query(..., ge=2020, le=2100),
    week: int = Query(..., ge=1, le=53),
    db: Session = Depends(get_db)
):
    """
    获取某一周的 AI 情感总结
    
    周定义：ISO 周（周一 ~ 周日）
    - week=1 表示当年第一个包含周四的周
    """
    couple = _get_couple(db)
    
    # 计算该周的周一和周日
    # ISO 周的第一天是周一
    jan4 = date(year, 1, 4)
    # 找到 year 第一周的周一
    first_monday = jan4 - timedelta(days=jan4.weekday())
    # 第 week 周的周一
    week_monday = first_monday + timedelta(weeks=week - 1)
    week_sunday = week_monday + timedelta(days=6)
    
    result = get_analyst().analyze_week(
        db, couple.id, week_monday, week_sunday
    )
    
    return {
        "couple_id": couple.id,
        "year": year,
        "week": week,
        "date_range": f"{week_monday} ~ {week_sunday}",
        **result
    }


@router.get("/monthly")
def monthly_analysis(
    year: int = Query(..., ge=2020, le=2100),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db)
):
    """
    获取某一月的 AI 情感总结
    """
    couple = _get_couple(db)
    result = get_analyst().analyze_month(db, couple.id, year, month)
    
    return {
        "couple_id": couple.id,
        "year": year,
        "month": month,
        **result
    }


@router.get("/weekly/current")
def current_week(db: Session = Depends(get_db)):
    """获取本周的 AI 情感总结"""
    today = date.today()
    return weekly_analysis(year=today.year, week=today.isocalendar()[1], db=db)


@router.get("/monthly/current")
def current_month(db: Session = Depends(get_db)):
    """获取本月的 AI 情感总结"""
    today = date.today()
    return monthly_analysis(year=today.year, month=today.month, db=db)
