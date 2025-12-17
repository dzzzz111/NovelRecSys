"""
生成模拟数据：小说数据和用户行为数据
"""
import os
import sys
import random
import pandas as pd
from datetime import datetime, timedelta

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from online.config import (
    DATA_DIR, NOVELS_FILE, BEHAVIORS_FILE, EMBEDDINGS_DIR,
    CATEGORIES, TAGS
)

# 小说名称模板
TITLE_TEMPLATES = [
    "{adj}{noun}之{action}",
    "{noun}{action}",
    "我的{adj}{identity}",
    "{identity}的{adj}人生",
    "{action}{noun}",
    "重生之{adj}{identity}",
    "穿越{noun}当{identity}",
    "{adj}修仙{action}记",
    "{identity}{action}",
    "我在{noun}中{action}",
]

TITLE_ADJ = ['绝世', '无敌', '至尊', '逆天', '神级', '超级', '最强', '顶级', '极品', '传奇']
TITLE_NOUN = ['都市', '异界', '仙界', '星际', '末世', '校园', '江湖', '皇宫', '职场', '娱乐圈']
TITLE_ACTION = ['崛起', '逆袭', '称霸', '修炼', '恋爱', '升级', '冒险', '征战', '归来', '觉醒']
TITLE_IDENTITY = ['高手', '天才', '总裁', '医生', '战神', '系统', '大佬', '女王', '影帝', '神豪']

# 作者名模板
AUTHOR_SURNAMES = ['辰东', '唐家三少', '天蚕土豆', '我吃西红柿', '梦入神机', '耳根', '猫腻', '烽火戏诸侯', '忘语', '妖夜']
AUTHOR_NAMES = ['东', '西', '南', '北', '风', '云', '雨', '雪', '月', '星', '日', '夜', '梦', '心', '情', '爱']


def generate_title():
    """生成小说标题"""
    template = random.choice(TITLE_TEMPLATES)
    return template.format(
        adj=random.choice(TITLE_ADJ),
        noun=random.choice(TITLE_NOUN),
        action=random.choice(TITLE_ACTION),
        identity=random.choice(TITLE_IDENTITY)
    )


def generate_author():
    """生成作者名"""
    if random.random() < 0.3:
        return random.choice(AUTHOR_SURNAMES)
    return random.choice(AUTHOR_NAMES) + random.choice(AUTHOR_NAMES) + random.choice(['大大', '君', '先生', ''])


def generate_description(title, category, tags):
    """生成小说简介"""
    templates = [
        f"一部精彩的{category}小说，讲述了{title}的故事，融合了{'、'.join(tags[:2])}等元素，引人入胜。",
        f"书中主角经历重重磨难，最终走向巅峰。这是一个关于{'、'.join(tags[:2])}的传奇故事。",
        f"当{tags[0]}遇上{tags[1] if len(tags) > 1 else '命运'}，一段不平凡的旅程就此开启...",
        f"本书融合了{category}与{'、'.join(tags[:2])}，为你带来全新的阅读体验。",
    ]
    return random.choice(templates)


def generate_novels(num_novels=1000):
    """生成小说数据"""
    print(f"📚 生成 {num_novels} 本小说数据...")
    
    novels = []
    used_titles = set()
    
    for i in range(num_novels):
        # 生成唯一标题
        title = generate_title()
        while title in used_titles:
            title = generate_title()
        used_titles.add(title)
        
        category = random.choice(CATEGORIES)
        num_tags = random.randint(2, 5)
        novel_tags = random.sample(TAGS, num_tags)
        
        novel = {
            'novel_id': i + 1,
            'title': title,
            'author': generate_author(),
            'category': category,
            'tags': '|'.join(novel_tags),
            'description': generate_description(title, category, novel_tags),
            'word_count': random.randint(100000, 5000000),
            'status': random.choice(['连载中', '已完结']),
            'rating': round(random.uniform(5.0, 9.8), 1),
            'rating_count': random.randint(100, 100000),
            'collect_count': random.randint(1000, 500000),
            'cover_url': f'/static/images/covers/cover_{(i % 20) + 1}.jpg',
            'create_time': (datetime.now() - timedelta(days=random.randint(1, 1000))).strftime('%Y-%m-%d'),
        }
        novels.append(novel)
    
    df = pd.DataFrame(novels)
    return df


def generate_behaviors(novels_df, num_users=500, avg_behaviors_per_user=20):
    """生成用户行为数据"""
    print(f"👤 生成 {num_users} 个用户的行为数据...")
    
    behaviors = []
    novel_ids = novels_df['novel_id'].tolist()
    
    for user_id in range(1, num_users + 1):
        # 每个用户的行为数量
        num_behaviors = random.randint(5, avg_behaviors_per_user * 2)
        
        # 用户偏好的类别（1-3个）
        preferred_categories = random.sample(CATEGORIES, random.randint(1, 3))
        
        # 筛选用户可能感兴趣的小说
        preferred_novels = novels_df[novels_df['category'].isin(preferred_categories)]['novel_id'].tolist()
        other_novels = novels_df[~novels_df['category'].isin(preferred_categories)]['novel_id'].tolist()
        
        # 80% 选择偏好类别，20% 随机
        user_novels = []
        for _ in range(num_behaviors):
            if random.random() < 0.8 and preferred_novels:
                user_novels.append(random.choice(preferred_novels))
            else:
                user_novels.append(random.choice(novel_ids))
        
        # 去重并生成行为序列
        seen_novels = set()
        base_time = datetime.now() - timedelta(days=random.randint(30, 365))
        
        for idx, novel_id in enumerate(user_novels):
            if novel_id in seen_novels:
                continue
            seen_novels.add(novel_id)
            
            # 生成行为时间（按顺序递增）
            behavior_time = base_time + timedelta(hours=idx * random.randint(1, 24))
            
            # 行为类型和评分
            behavior_type = random.choices(
                ['read', 'like', 'collect', 'rate'],
                weights=[0.6, 0.15, 0.15, 0.1]
            )[0]
            
            rating = None
            if behavior_type == 'rate':
                rating = round(random.uniform(3.0, 5.0), 1)
            elif behavior_type == 'read':
                # 阅读可能也会打分
                if random.random() < 0.3:
                    rating = round(random.uniform(3.0, 5.0), 1)
            
            reading_progress = round(random.uniform(0.1, 1.0), 2) if behavior_type == 'read' else None
            
            behavior = {
                'user_id': user_id,
                'novel_id': novel_id,
                'behavior_type': behavior_type,
                'rating': rating,
                'reading_progress': reading_progress,
                'timestamp': behavior_time.strftime('%Y-%m-%d %H:%M:%S'),
            }
            behaviors.append(behavior)
    
    df = pd.DataFrame(behaviors)
    # 按时间排序
    df = df.sort_values(['user_id', 'timestamp']).reset_index(drop=True)
    return df


def main():
    """主函数"""
    print("=" * 50)
    print("🚀 开始生成模拟数据...")
    print("=" * 50)
    
    # 确保目录存在
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(EMBEDDINGS_DIR, exist_ok=True)
    
    # 生成小说数据
    novels_df = generate_novels(1000)
    novels_df.to_csv(NOVELS_FILE, index=False, encoding='utf-8')
    print(f"✅ 小说数据已保存: {NOVELS_FILE}")
    print(f"   - 共 {len(novels_df)} 本小说")
    print(f"   - 分类分布: {novels_df['category'].value_counts().to_dict()}")
    
    # 生成用户行为数据
    behaviors_df = generate_behaviors(novels_df, num_users=500, avg_behaviors_per_user=20)
    behaviors_df.to_csv(BEHAVIORS_FILE, index=False, encoding='utf-8')
    print(f"✅ 用户行为数据已保存: {BEHAVIORS_FILE}")
    print(f"   - 共 {behaviors_df['user_id'].nunique()} 个用户")
    print(f"   - 共 {len(behaviors_df)} 条行为记录")
    
    print("=" * 50)
    print("🎉 数据生成完成！")
    print("=" * 50)


if __name__ == "__main__":
    main()
