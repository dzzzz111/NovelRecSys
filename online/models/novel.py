"""
数据模型定义
"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class Novel:
    """小说数据模型"""
    novel_id: int
    title: str
    author: str
    category: str
    tags: List[str]
    description: str
    word_count: int
    status: str
    rating: float
    rating_count: int
    collect_count: int
    cover_url: str
    create_time: str
    embedding: Optional[List[float]] = None
    
    def to_dict(self):
        return {
            'novel_id': self.novel_id,
            'title': self.title,
            'author': self.author,
            'category': self.category,
            'tags': self.tags,
            'description': self.description,
            'word_count': self.word_count,
            'word_count_display': self.format_word_count(),
            'status': self.status,
            'rating': self.rating,
            'rating_count': self.rating_count,
            'collect_count': self.collect_count,
            'cover_url': self.cover_url,
            'create_time': self.create_time,
        }
    
    def format_word_count(self):
        """格式化字数显示"""
        if self.word_count >= 10000:
            return f"{self.word_count / 10000:.1f}万字"
        return f"{self.word_count}字"


@dataclass
class User:
    """用户数据模型"""
    user_id: int
    read_novels: List[int] = field(default_factory=list)
    liked_novels: List[int] = field(default_factory=list)
    collected_novels: List[int] = field(default_factory=list)
    preferred_categories: List[str] = field(default_factory=list)
    embedding: Optional[List[float]] = None
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'read_count': len(self.read_novels),
            'liked_count': len(self.liked_novels),
            'collected_count': len(self.collected_novels),
            'preferred_categories': self.preferred_categories,
        }


@dataclass
class Behavior:
    """用户行为数据模型"""
    user_id: int
    novel_id: int
    behavior_type: str
    rating: Optional[float] = None
    reading_progress: Optional[float] = None
    timestamp: Optional[str] = None
