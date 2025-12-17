"""
推荐服务
整合多种推荐策略，提供统一的推荐接口
"""
from typing import List, Optional
from online.services.data_manager import data_manager
from online.recommenders.embedding_rec import embedding_recommender
from online.models import Novel


class RecommendationService:
    """推荐服务"""
    
    @staticmethod
    def initialize():
        """初始化推荐服务"""
        # 加载 Embedding 到推荐器
        embedding_recommender.load_embeddings(
            data_manager.novel_embeddings,
            data_manager.user_embeddings
        )
    
    @staticmethod
    def get_similar_novels(novel_id: int, size: int = 10) -> List[dict]:
        """
        获取相似小说推荐
        多路召回 + 排序
        """
        novel = data_manager.get_novel(novel_id)
        if not novel:
            return []
        
        candidates = {}
        
        # 1. Embedding 召回
        emb_results = embedding_recommender.get_similar_novels(novel_id, size * 2)
        for nid, score in emb_results:
            candidates[nid] = {'emb_score': score, 'tag_score': 0}
        
        # 2. 标签召回
        tag_novels = data_manager.get_novels_by_tags(novel.tags, size * 2)
        for n in tag_novels:
            if n.novel_id != novel_id:
                if n.novel_id in candidates:
                    # 计算标签重合度
                    common_tags = len(set(novel.tags) & set(n.tags))
                    candidates[n.novel_id]['tag_score'] = common_tags / len(novel.tags)
                else:
                    common_tags = len(set(novel.tags) & set(n.tags))
                    candidates[n.novel_id] = {
                        'emb_score': 0, 
                        'tag_score': common_tags / len(novel.tags)
                    }
        
        # 3. 同类别召回（作为补充）
        category_novels = data_manager.get_novels_by_category(novel.category, size)
        for n in category_novels:
            if n.novel_id != novel_id and n.novel_id not in candidates:
                candidates[n.novel_id] = {'emb_score': 0, 'tag_score': 0, 'category_match': True}
        
        # 4. 综合排序
        def compute_score(nid, scores):
            n = data_manager.get_novel(nid)
            if not n:
                return 0
            # 综合得分 = Embedding相似度 * 0.5 + 标签相似度 * 0.3 + 评分 * 0.2
            emb_score = scores.get('emb_score', 0)
            tag_score = scores.get('tag_score', 0)
            rating_score = n.rating / 10
            return emb_score * 0.5 + tag_score * 0.3 + rating_score * 0.2
        
        ranked = sorted(candidates.items(), key=lambda x: compute_score(x[0], x[1]), reverse=True)
        
        # 5. 返回结果
        results = []
        for nid, _ in ranked[:size]:
            n = data_manager.get_novel(nid)
            if n:
                results.append(n.to_dict())
        
        return results
    
    @staticmethod
    def get_for_you(user_id: int, size: int = 10) -> List[dict]:
        """
        获取个性化推荐
        """
        user = data_manager.get_user(user_id)
        candidates = set()
        
        # 如果用户存在且有 Embedding
        if user and user.embedding:
            # 1. 基于用户 Embedding 召回
            emb_results = embedding_recommender.get_user_recommendations(
                user_id, size * 3, exclude_ids=user.read_novels
            )
            candidates.update([nid for nid, _ in emb_results])
        
        # 2. 基于用户偏好类别召回
        if user and user.preferred_categories:
            for category in user.preferred_categories[:2]:
                cat_novels = data_manager.get_novels_by_category(category, size)
                candidates.update([n.novel_id for n in cat_novels])
        
        # 3. 热门兜底
        popular = data_manager.get_popular_novels(size)
        candidates.update([n.novel_id for n in popular])
        
        # 4. 过滤已读
        if user:
            candidates -= set(user.read_novels)
        
        # 5. 排序（简单按评分）
        novel_list = []
        for nid in candidates:
            n = data_manager.get_novel(nid)
            if n:
                novel_list.append(n)
        
        novel_list.sort(key=lambda x: x.rating, reverse=True)
        
        return [n.to_dict() for n in novel_list[:size]]
    
    @staticmethod
    def get_popular(category: str = None, size: int = 10) -> List[dict]:
        """获取热门推荐"""
        novels = data_manager.get_popular_novels(size, category)
        return [n.to_dict() for n in novels]
    
    @staticmethod
    def get_latest(size: int = 10) -> List[dict]:
        """获取最新小说"""
        novels = data_manager.get_latest_novels(size)
        return [n.to_dict() for n in novels]
    
    @staticmethod
    def get_by_category(category: str, size: int = 10, sort_by: str = 'rating') -> List[dict]:
        """按分类获取小说"""
        novels = data_manager.get_novels_by_category(category, size, sort_by)
        return [n.to_dict() for n in novels]
