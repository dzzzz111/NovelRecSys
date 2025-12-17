"""
基于 Embedding 的推荐器
"""
import numpy as np
from typing import List, Dict, Optional, Tuple


class EmbeddingRecommender:
    """基于 Embedding 相似度的推荐器"""
    
    def __init__(self):
        self.novel_embeddings: Dict[int, np.ndarray] = {}
        self.user_embeddings: Dict[int, np.ndarray] = {}
        self.novel_ids: List[int] = []
        self.embedding_matrix: Optional[np.ndarray] = None
    
    def load_embeddings(self, novel_emb: Dict[int, List[float]], 
                        user_emb: Dict[int, List[float]] = None):
        """加载 Embedding 数据"""
        # 加载小说 Embedding
        self.novel_embeddings = {
            nid: np.array(emb) for nid, emb in novel_emb.items()
        }
        self.novel_ids = list(self.novel_embeddings.keys())
        
        if self.novel_ids:
            self.embedding_matrix = np.array([
                self.novel_embeddings[nid] for nid in self.novel_ids
            ])
            # L2 归一化
            norms = np.linalg.norm(self.embedding_matrix, axis=1, keepdims=True)
            norms[norms == 0] = 1  # 避免除零
            self.embedding_matrix = self.embedding_matrix / norms
        
        # 加载用户 Embedding
        if user_emb:
            self.user_embeddings = {
                uid: np.array(emb) for uid, emb in user_emb.items()
            }
    
    def get_similar_novels(self, novel_id: int, top_k: int = 10, 
                           exclude_ids: List[int] = None) -> List[Tuple[int, float]]:
        """
        获取相似小说
        返回 [(novel_id, similarity_score), ...]
        """
        if novel_id not in self.novel_embeddings or self.embedding_matrix is None:
            return []
        
        # 获取查询向量并归一化
        query_emb = self.novel_embeddings[novel_id]
        query_norm = np.linalg.norm(query_emb)
        if query_norm == 0:
            return []
        query_emb = query_emb / query_norm
        
        # 计算余弦相似度
        similarities = np.dot(self.embedding_matrix, query_emb)
        
        # 排序
        sorted_indices = np.argsort(similarities)[::-1]
        
        results = []
        exclude_set = set(exclude_ids or [])
        exclude_set.add(novel_id)  # 排除自己
        
        for idx in sorted_indices:
            nid = self.novel_ids[idx]
            if nid not in exclude_set:
                results.append((nid, float(similarities[idx])))
                if len(results) >= top_k:
                    break
        
        return results
    
    def get_user_recommendations(self, user_id: int, top_k: int = 10,
                                  exclude_ids: List[int] = None) -> List[Tuple[int, float]]:
        """
        基于用户 Embedding 的个性化推荐
        返回 [(novel_id, similarity_score), ...]
        """
        if user_id not in self.user_embeddings or self.embedding_matrix is None:
            return []
        
        # 获取用户向量并归一化
        user_emb = self.user_embeddings[user_id]
        user_norm = np.linalg.norm(user_emb)
        if user_norm == 0:
            return []
        user_emb = user_emb / user_norm
        
        # 计算余弦相似度
        similarities = np.dot(self.embedding_matrix, user_emb)
        
        # 排序
        sorted_indices = np.argsort(similarities)[::-1]
        
        results = []
        exclude_set = set(exclude_ids or [])
        
        for idx in sorted_indices:
            nid = self.novel_ids[idx]
            if nid not in exclude_set:
                results.append((nid, float(similarities[idx])))
                if len(results) >= top_k:
                    break
        
        return results


# 全局单例
embedding_recommender = EmbeddingRecommender()
