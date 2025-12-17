"""
小说推荐系统配置文件
"""
import os

# 项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 数据目录
DATA_DIR = os.path.join(BASE_DIR, "data")
NOVELS_FILE = os.path.join(DATA_DIR, "novels.csv")
BEHAVIORS_FILE = os.path.join(DATA_DIR, "behaviors.csv")
EMBEDDINGS_DIR = os.path.join(DATA_DIR, "embeddings")
NOVEL_EMB_FILE = os.path.join(EMBEDDINGS_DIR, "novel_embeddings.csv")
USER_EMB_FILE = os.path.join(EMBEDDINGS_DIR, "user_embeddings.csv")

# 模板和静态文件目录
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

# Embedding 配置
EMBEDDING_DIM = 64
WINDOW_SIZE = 5
MIN_COUNT = 1
EPOCHS = 10

# 推荐配置
DEFAULT_REC_SIZE = 10
MAX_REC_SIZE = 50
POPULAR_CACHE_TTL = 3600  # 1小时

# 小说分类
CATEGORIES = ['玄幻', '都市', '言情', '科幻', '历史', '悬疑', '武侠', '仙侠', '游戏', '体育']

# 小说标签
TAGS = [
    '热血', '升级', '爽文', '虐恋', '甜宠', '系统', '穿越', '重生', 
    '无敌', '废柴逆袭', '腹黑', '霸道总裁', '青梅竹马', '破案',
    '末日', '星际', '机甲', '修仙', '宫斗', '种田'
]
