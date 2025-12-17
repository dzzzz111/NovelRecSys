"""
数据管理器
负责加载和管理所有数据（类似 SparrowRecSys 的 DataManager）
"""
import os
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from collections import defaultdict

from online.config import (
    NOVELS_FILE, BEHAVIORS_FILE, NOVEL_EMB_FILE, USER_EMB_FILE,
    CATEGORIES
)
from online.models import Novel, User


class DataManager:
    """数据管理器 - 单例模式"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if DataManager._initialized:
            return
        
        self.novels: Dict[int, Novel] = {}
        self.users: Dict[int, User] = {}
        self.category_index: Dict[str, List[Novel]] = defaultdict(list)
        self.tag_index: Dict[str, List[Novel]] = defaultdict(list)
        self.novel_embeddings: Dict[int, List[float]] = {}
        self.user_embeddings: Dict[int, List[float]] = {}
        
        DataManager._initialized = True
    
    def load_all(self):
        """加载所有数据"""
        print("=" * 50)
        print("🚀 开始加载数据...")
        print("=" * 50)
        
        self.load_novels()
        self.load_behaviors()
        self.load_embeddings()
        
        print("=" * 50)
        print("✅ 数据加载完成！")
        print("=" * 50)
    
    def load_novels(self):
        """加载小说数据"""
        if not os.path.exists(NOVELS_FILE):
            print(f"⚠️ 小说数据文件不存在: {NOVELS_FILE}")
            return
        
        print(f"📚 加载小说数据: {NOVELS_FILE}")
        df = pd.read_csv(NOVELS_FILE)
        
        for _, row in df.iterrows():
            tags = row['tags'].split('|') if pd.notna(row['tags']) else []
            
            novel = Novel(
                novel_id=int(row['novel_id']),
                title=row['title'],
                author=row['author'],
                category=row['category'],
                tags=tags,
                description=row['description'],
                word_count=int(row['word_count']),
                status=row['status'],
                rating=float(row['rating']),
                rating_count=int(row['rating_count']),
                collect_count=int(row['collect_count']),
                cover_url=row['cover_url'],
                create_time=row['create_time'],
            )
            
            self.novels[novel.novel_id] = novel
            self.category_index[novel.category].append(novel)
            for tag in novel.tags:
                self.tag_index[tag].append(novel)
        
        print(f"   ✅ 已加载 {len(self.novels)} 本小说")
    
    def load_behaviors(self):
        """加载用户行为数据，构建用户画像"""
        if not os.path.exists(BEHAVIORS_FILE):
            print(f"⚠️ 行为数据文件不存在: {BEHAVIORS_FILE}")
            return
        
        print(f"👤 加载用户行为数据: {BEHAVIORS_FILE}")
        df = pd.read_csv(BEHAVIORS_FILE)
        
        # 按用户分组统计
        user_behaviors = defaultdict(lambda: {
            'read': set(), 'like': set(), 'collect': set(), 'categories': defaultdict(int)
        })
        
        for _, row in df.iterrows():
            user_id = int(row['user_id'])
            novel_id = int(row['novel_id'])
            behavior_type = row['behavior_type']
            
            if behavior_type == 'read':
                user_behaviors[user_id]['read'].add(novel_id)
            elif behavior_type == 'like':
                user_behaviors[user_id]['like'].add(novel_id)
            elif behavior_type == 'collect':
                user_behaviors[user_id]['collect'].add(novel_id)
            
            # 统计用户偏好类别
            if novel_id in self.novels:
                category = self.novels[novel_id].category
                user_behaviors[user_id]['categories'][category] += 1
        
        # 创建用户对象
        for user_id, data in user_behaviors.items():
            # 按频次排序获取偏好类别
            preferred = sorted(data['categories'].items(), key=lambda x: -x[1])
            preferred_categories = [cat for cat, _ in preferred[:3]]
            
            user = User(
                user_id=user_id,
                read_novels=list(data['read']),
                liked_novels=list(data['like']),
                collected_novels=list(data['collect']),
                preferred_categories=preferred_categories,
            )
            self.users[user_id] = user
        
        print(f"   ✅ 已加载 {len(self.users)} 个用户画像")
    
    def load_embeddings(self):
        """加载 Embedding 向量"""
        # 加载小说 Embedding
        if os.path.exists(NOVEL_EMB_FILE):
            print(f"🧠 加载小说 Embedding: {NOVEL_EMB_FILE}")
            df = pd.read_csv(NOVEL_EMB_FILE)
            for _, row in df.iterrows():
                novel_id = int(row['novel_id'])
                emb = [float(x) for x in row['embedding'].split()]
                self.novel_embeddings[novel_id] = emb
                if novel_id in self.novels:
                    self.novels[novel_id].embedding = emb
            print(f"   ✅ 已加载 {len(self.novel_embeddings)} 个小说 Embedding")
        else:
            print(f"⚠️ 小说 Embedding 文件不存在，将使用基础推荐")
        
        # 加载用户 Embedding
        if os.path.exists(USER_EMB_FILE):
            print(f"🧠 加载用户 Embedding: {USER_EMB_FILE}")
            df = pd.read_csv(USER_EMB_FILE)
            for _, row in df.iterrows():
                user_id = int(row['user_id'])
                emb = [float(x) for x in row['embedding'].split()]
                self.user_embeddings[user_id] = emb
                if user_id in self.users:
                    self.users[user_id].embedding = emb
            print(f"   ✅ 已加载 {len(self.user_embeddings)} 个用户 Embedding")
    
    # ==================== 查询方法 ====================
    
    def get_novel(self, novel_id: int) -> Optional[Novel]:
        """根据 ID 获取小说"""
        return self.novels.get(novel_id)
    
    def get_user(self, user_id: int) -> Optional[User]:
        """根据 ID 获取用户"""
        return self.users.get(user_id)
    
    def get_novels_by_category(self, category: str, size: int = 10, sort_by: str = 'rating') -> List[Novel]:
        """按分类获取小说"""
        novels = self.category_index.get(category, [])
        return self._sort_novels(novels, sort_by)[:size]
    
    def get_novels_by_tags(self, tags: List[str], size: int = 10) -> List[Novel]:
        """按标签获取小说"""
        # 使用字典按 novel_id 去重，避免 Novel 对象不可哈希的问题
        novel_dict = {}
        for tag in tags:
            for novel in self.tag_index.get(tag, []):
                novel_dict[novel.novel_id] = novel
        novels = list(novel_dict.values())
        return self._sort_novels(novels, 'rating')[:size]
    
    def get_popular_novels(self, size: int = 10, category: str = None) -> List[Novel]:
        """获取热门小说"""
        if category:
            novels = self.category_index.get(category, [])
        else:
            novels = list(self.novels.values())
        
        # 按收藏数和评分综合排序
        novels = sorted(novels, key=lambda x: (x.collect_count * 0.7 + x.rating_count * 0.3), reverse=True)
        return novels[:size]
    
    def get_latest_novels(self, size: int = 10) -> List[Novel]:
        """获取最新小说"""
        novels = list(self.novels.values())
        novels = sorted(novels, key=lambda x: x.create_time, reverse=True)
        return novels[:size]
    
    def get_all_novels(self, page: int = 1, page_size: int = 20, 
                       category: str = None, sort_by: str = 'rating') -> tuple:
        """分页获取小说列表"""
        if category:
            novels = self.category_index.get(category, [])
        else:
            novels = list(self.novels.values())
        
        novels = self._sort_novels(novels, sort_by)
        
        total = len(novels)
        start = (page - 1) * page_size
        end = start + page_size
        
        return novels[start:end], total
    
    def _sort_novels(self, novels: List[Novel], sort_by: str) -> List[Novel]:
        """排序小说列表"""
        if sort_by == 'rating':
            return sorted(novels, key=lambda x: x.rating, reverse=True)
        elif sort_by == 'collect':
            return sorted(novels, key=lambda x: x.collect_count, reverse=True)
        elif sort_by == 'latest':
            return sorted(novels, key=lambda x: x.create_time, reverse=True)
        elif sort_by == 'word_count':
            return sorted(novels, key=lambda x: x.word_count, reverse=True)
        return novels
    
    def get_categories(self) -> List[dict]:
        """获取所有分类及数量"""
        return [
            {'name': cat, 'count': len(self.category_index.get(cat, []))}
            for cat in CATEGORIES
        ]


# 全局单例
data_manager = DataManager()
