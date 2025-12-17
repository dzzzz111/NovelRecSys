"""
推荐相关 API
"""
from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from online.recommenders import RecommendationService
from online.services.data_manager import data_manager

router = APIRouter()


@router.get("/popular")
async def get_popular(
    category: Optional[str] = None,
    size: int = Query(default=10, ge=1, le=50)
):
    """
    获取热门推荐
    """
    novels = RecommendationService.get_popular(category, size)
    return {
        'code': 0,
        'data': novels
    }


@router.get("/latest")
async def get_latest(
    size: int = Query(default=10, ge=1, le=50)
):
    """
    获取最新小说
    """
    novels = RecommendationService.get_latest(size)
    return {
        'code': 0,
        'data': novels
    }


@router.get("/similar/{novel_id}")
async def get_similar(
    novel_id: int,
    size: int = Query(default=10, ge=1, le=50)
):
    """
    获取相似小说推荐
    """
    novel = data_manager.get_novel(novel_id)
    if not novel:
        raise HTTPException(status_code=404, detail="小说不存在")
    
    similar = RecommendationService.get_similar_novels(novel_id, size)
    return {
        'code': 0,
        'data': {
            'source_novel': novel.to_dict(),
            'recommendations': similar
        }
    }


@router.get("/foryou/{user_id}")
async def get_for_you(
    user_id: int,
    size: int = Query(default=10, ge=1, le=50)
):
    """
    获取个性化推荐
    """
    recommendations = RecommendationService.get_for_you(user_id, size)
    user = data_manager.get_user(user_id)
    
    return {
        'code': 0,
        'data': {
            'user': user.to_dict() if user else {'user_id': user_id},
            'recommendations': recommendations
        }
    }


@router.get("/category/{category}")
async def get_by_category(
    category: str,
    size: int = Query(default=10, ge=1, le=50),
    sort_by: str = Query(default='rating', regex='^(rating|collect|latest)$')
):
    """
    按分类获取推荐
    """
    novels = RecommendationService.get_by_category(category, size, sort_by)
    return {
        'code': 0,
        'data': novels
    }
