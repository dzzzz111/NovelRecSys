"""
Embedding 训练模块
基于用户阅读序列训练小说 Embedding（类似 Item2Vec）
"""
import os
import sys
import pandas as pd
import numpy as np
from gensim.models import Word2Vec

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from online.config import (
    BEHAVIORS_FILE, NOVEL_EMB_FILE, USER_EMB_FILE, EMBEDDINGS_DIR,
    EMBEDDING_DIM, WINDOW_SIZE, MIN_COUNT, EPOCHS
)


def load_behaviors():
    """加载用户行为数据"""
    print("📖 加载用户行为数据...")
    df = pd.read_csv(BEHAVIORS_FILE)
    print(f"   - 共 {len(df)} 条行为记录")
    return df


def generate_user_sequences(behaviors_df):
    """
    生成用户阅读序列
    将每个用户的阅读历史按时间排序，形成序列
    """
    print("🔄 生成用户阅读序列...")
    
    # 按用户和时间排序
    df = behaviors_df.sort_values(['user_id', 'timestamp'])
    
    # 按用户分组，生成小说ID序列
    user_sequences = (
        df.groupby('user_id')['novel_id']
        .apply(lambda x: [str(nid) for nid in x.tolist()])
        .tolist()
    )
    
    # 过滤掉太短的序列
    user_sequences = [seq for seq in user_sequences if len(seq) >= 3]
    
    print(f"   - 共 {len(user_sequences)} 个有效用户序列")
    print(f"   - 平均序列长度: {np.mean([len(s) for s in user_sequences]):.1f}")
    
    return user_sequences


def train_novel_embedding(sequences):
    """
    训练小说 Embedding 模型
    使用 Word2Vec 算法，将小说 ID 视为"词"，用户序列视为"句子"
    """
    print(f"🧠 训练 Embedding 模型 (维度={EMBEDDING_DIM}, 窗口={WINDOW_SIZE})...")
    
    model = Word2Vec(
        sentences=sequences,
        vector_size=EMBEDDING_DIM,
        window=WINDOW_SIZE,
        min_count=MIN_COUNT,
        workers=4,
        epochs=EPOCHS,
        sg=1,  # Skip-gram
    )
    
    print(f"   - 词汇表大小: {len(model.wv)}")
    
    return model


def save_novel_embeddings(model):
    """保存小说 Embedding 到文件"""
    print("💾 保存小说 Embedding...")
    
    os.makedirs(EMBEDDINGS_DIR, exist_ok=True)
    
    embeddings = []
    for novel_id in model.wv.key_to_index:
        emb_str = ' '.join([f'{v:.6f}' for v in model.wv[novel_id]])
        embeddings.append({
            'novel_id': novel_id,
            'embedding': emb_str
        })
    
    df = pd.DataFrame(embeddings)
    df.to_csv(NOVEL_EMB_FILE, index=False)
    print(f"   ✅ 已保存 {len(df)} 个小说 Embedding 到 {NOVEL_EMB_FILE}")


def generate_user_embeddings(behaviors_df, model):
    """
    生成用户 Embedding
    通过平均用户阅读过的小说的 Embedding 来生成
    """
    print("👤 生成用户 Embedding...")
    
    user_embeddings = []
    
    # 按用户分组
    grouped = behaviors_df.groupby('user_id')['novel_id'].apply(list)
    
    for user_id, novel_ids in grouped.items():
        # 收集有效的小说 Embedding
        valid_embs = []
        for nid in novel_ids:
            nid_str = str(nid)
            if nid_str in model.wv:
                valid_embs.append(model.wv[nid_str])
        
        if valid_embs:
            # 平均池化
            user_emb = np.mean(valid_embs, axis=0)
            emb_str = ' '.join([f'{v:.6f}' for v in user_emb])
            user_embeddings.append({
                'user_id': user_id,
                'embedding': emb_str
            })
    
    df = pd.DataFrame(user_embeddings)
    df.to_csv(USER_EMB_FILE, index=False)
    print(f"   ✅ 已保存 {len(df)} 个用户 Embedding 到 {USER_EMB_FILE}")


def find_similar_novels(model, novel_id, top_k=10):
    """查找相似小说"""
    novel_id_str = str(novel_id)
    if novel_id_str not in model.wv:
        return []
    
    similar = model.wv.most_similar(novel_id_str, topn=top_k)
    return [(int(nid), score) for nid, score in similar]


def main():
    """主函数"""
    print("=" * 50)
    print("🚀 开始训练 Embedding 模型...")
    print("=" * 50)
    
    # 检查数据文件是否存在
    if not os.path.exists(BEHAVIORS_FILE):
        print("❌ 错误: 行为数据文件不存在，请先运行 generate_data.py")
        return
    
    # 1. 加载数据
    behaviors_df = load_behaviors()
    
    # 2. 生成用户序列
    sequences = generate_user_sequences(behaviors_df)
    
    # 3. 训练模型
    model = train_novel_embedding(sequences)
    
    # 4. 保存小说 Embedding
    save_novel_embeddings(model)
    
    # 5. 生成并保存用户 Embedding
    generate_user_embeddings(behaviors_df, model)
    
    # 6. 测试：找相似小说
    print("\n📊 测试相似小说查找:")
    test_novel_id = 1
    similar = find_similar_novels(model, test_novel_id, top_k=5)
    print(f"   与小说 {test_novel_id} 相似的小说: {similar}")
    
    print("=" * 50)
    print("🎉 Embedding 训练完成！")
    print("=" * 50)


if __name__ == "__main__":
    main()
