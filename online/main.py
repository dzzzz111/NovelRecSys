"""
小说推荐系统 - FastAPI 主入口
"""
import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager

from online.config import STATIC_DIR, TEMPLATES_DIR
from online.api.novels import router as novels_router
from online.api.recommendations import router as recommendations_router
from online.services.data_manager import data_manager
from online.recommenders import RecommendationService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时加载数据
    print("\n" + "=" * 50)
    print("📚 小说推荐系统启动中...")
    print("=" * 50 + "\n")
    
    data_manager.load_all()
    RecommendationService.initialize()
    
    print("\n" + "=" * 50)
    print("🎉 系统启动完成！")
    print("📍 访问地址: http://localhost:8000")
    print("=" * 50 + "\n")
    
    yield
    
    # 关闭时清理
    print("\n👋 系统关闭中...")


# 创建应用
app = FastAPI(
    title="小说推荐系统",
    description="一个基于 Embedding 的小说推荐系统",
    version="1.0.0",
    lifespan=lifespan
)

# 挂载静态文件
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# 模板引擎
templates = Jinja2Templates(directory=TEMPLATES_DIR) if os.path.exists(TEMPLATES_DIR) else None

# 注册 API 路由
app.include_router(novels_router, prefix="/api/novels", tags=["小说"])
app.include_router(recommendations_router, prefix="/api/rec", tags=["推荐"])


# ==================== 页面路由 ====================

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """首页"""
    if templates:
        categories = data_manager.get_categories()
        popular = RecommendationService.get_popular(size=12)
        latest = RecommendationService.get_latest(size=12)
        return templates.TemplateResponse("index.html", {
            "request": request,
            "categories": categories,
            "popular_novels": popular,
            "latest_novels": latest,
        })
    return HTMLResponse("<h1>小说推荐系统</h1><p>请访问 /api/docs 查看 API 文档</p>")


@app.get("/novel/{novel_id}", response_class=HTMLResponse)
async def novel_detail(request: Request, novel_id: int):
    """小说详情页"""
    if templates:
        novel = data_manager.get_novel(novel_id)
        if novel:
            similar = RecommendationService.get_similar_novels(novel_id, 10)
            return templates.TemplateResponse("novel.html", {
                "request": request,
                "novel": novel.to_dict(),
                "similar_novels": similar,
            })
    return HTMLResponse("<h1>小说不存在</h1>")


@app.get("/category/{category}", response_class=HTMLResponse)
async def category_page(request: Request, category: str):
    """分类页"""
    if templates:
        novels, total = data_manager.get_all_novels(1, 24, category, 'rating')
        return templates.TemplateResponse("category.html", {
            "request": request,
            "category": category,
            "novels": [n.to_dict() for n in novels],
            "total": total,
        })
    return HTMLResponse(f"<h1>{category}分类</h1>")


@app.get("/user/{user_id}", response_class=HTMLResponse)
async def user_page(request: Request, user_id: int):
    """用户推荐页"""
    if templates:
        user = data_manager.get_user(user_id)
        recommendations = RecommendationService.get_for_you(user_id, 20)
        return templates.TemplateResponse("user.html", {
            "request": request,
            "user": user.to_dict() if user else {'user_id': user_id},
            "recommendations": recommendations,
        })
    return HTMLResponse(f"<h1>用户 {user_id} 的推荐</h1>")


# ==================== 健康检查 ====================

@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "ok",
        "novels_count": len(data_manager.novels),
        "users_count": len(data_manager.users),
        "embeddings_count": len(data_manager.novel_embeddings)
    }
