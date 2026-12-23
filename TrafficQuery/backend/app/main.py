"""应用入口：创建 FastAPI 实例、注册路由、挂载 CORS。"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.modules.auth.router import router as auth_router
from app.modules.favorite.router import router as favorite_router
from app.modules.journey.router import router as journey_router
from app.modules.line.admin_router import admin_router as line_admin_router
from app.modules.line.router import router as line_router
from app.modules.station.admin_router import router as station_admin_router
from app.modules.station.router import router as station_router
from app.modules.stats.router import router as stats_router
from app.modules.transfer.router import admin_router as transfer_admin_router
from app.modules.user.router import admin_router as user_admin_router
from app.modules.user.router import router as user_router

app = FastAPI(
    title="城市地铁查询系统 API",
    description="TrafficQuery 后端接口",
    version="0.1.0",
)

origins = [item.strip() for item in settings.cors_origins.split(",") if item.strip()]

#中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["系统"], summary="健康检查")
def health() -> dict:
    return {"status": "ok"}


app.include_router(auth_router)
app.include_router(line_router)
app.include_router(line_admin_router)
app.include_router(station_router)
app.include_router(station_admin_router)
app.include_router(journey_router)
app.include_router(favorite_router)
app.include_router(user_router)
app.include_router(user_admin_router)
app.include_router(stats_router)
app.include_router(transfer_admin_router)
