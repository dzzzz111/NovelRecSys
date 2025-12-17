# 小说推荐系统 (NovelRecSys)

一个基于 Python + FastAPI 的小说推荐系统，实现个性化推荐和相似推荐功能。

## 项目结构

```
NovelRecSys/
├── data/                   # 数据目录
│   ├── novels.csv          # 小说数据
│   ├── behaviors.csv       # 用户行为数据
│   └── embeddings/         # Embedding向量
├── offline/                # 离线训练模块
│   ├── generate_data.py    # 生成模拟数据
│   ├── embedding.py        # Embedding训练
│   └── feature_eng.py      # 特征工程
├── online/                 # 在线服务模块
│   ├── main.py             # FastAPI入口
│   ├── config.py           # 配置文件
│   ├── api/                # API路由
│   ├── services/           # 业务服务
│   ├── recommenders/       # 推荐算法
│   └── models/             # 数据模型
├── static/                 # 静态资源
│   ├── css/
│   ├── js/
│   └── images/
├── templates/              # HTML模板
├── requirements.txt        # Python依赖
└── README.md
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 生成模拟数据

```bash
python offline/generate_data.py
```

### 3. 训练Embedding模型

```bash
python offline/embedding.py
```

### 4. 启动服务

```bash
python -m uvicorn online.main:app --reload --port 8000
```

### 5. 访问系统

浏览器打开: http://localhost:8000

## API 接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/novels` | GET | 获取小说列表 |
| `/api/novels/{id}` | GET | 获取小说详情 |
| `/api/rec/popular` | GET | 热门推荐 |
| `/api/rec/similar/{id}` | GET | 相似小说推荐 |
| `/api/rec/foryou/{user_id}` | GET | 个性化推荐 |

## 技术栈

- **后端**: Python 3.9+ / FastAPI
- **推荐算法**: Gensim (Word2Vec) / NumPy
- **数据存储**: CSV + 内存缓存
- **前端**: HTML + CSS + JavaScript
