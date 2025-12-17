"""
小说相关 API
"""
from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from online.services.data_manager import data_manager
from online.config import CATEGORIES

router = APIRouter()


@router.get("")
async def get_novels(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    category: Optional[str] = None,
    sort_by: str = Query(default='rating', regex='^(rating|collect|latest|word_count)$')
):
    """
    获取小说列表（分页）
    """
    novels, total = data_manager.get_all_novels(page, page_size, category, sort_by)
    return {
        'code': 0,
        'data': {
            'novels': [n.to_dict() for n in novels],
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        }
    }


@router.get("/categories")
async def get_categories():
    """
    获取所有分类
    """
    return {
        'code': 0,
        'data': data_manager.get_categories()
    }


@router.get("/{novel_id}")
async def get_novel(novel_id: int):
    """
    获取小说详情
    """
    novel = data_manager.get_novel(novel_id)
    if not novel:
        raise HTTPException(status_code=404, detail="小说不存在")
    
    return {
        'code': 0,
        'data': novel.to_dict()
    }
