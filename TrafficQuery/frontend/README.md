# 城市地铁查询系统 · 前端

技术栈：Vue 3 + Vite + Element Plus + Vue Router + Pinia + Axios + ECharts。

## 启动

后端（先启动）：

```bash
conda activate trafficquery
cd ../backend
uvicorn app.main:app --reload
```

前端：

```bash
cd frontend
pnpm dev
# 或者
bash scripts/dev.sh
```

访问：<http://127.0.0.1:5173>

默认管理员：`admin / admin123`。

## 已完成页面

| 角色 | 页面 | 状态 |
|---|---|---|
| 公共 | 登录 / 注册 | 已接后端 `/auth/login`、`/auth/register` |
| 用户 | 首页、线路查询、线路详情、收藏、历史、个人中心 | 页面完成，查询/收藏用演示数据 |
| 管理员 | 数据概览、用户管理、线路管理、站点管理、换乘管理 | 页面完成，CRUD 用演示数据 |

管理端线路管理包含 **穿梭框分配站点**；换乘管理包含 **复兴路 ⇄ 紫阳湖 出站虚拟换乘**示例；数据概览使用 ECharts。

## 说明

- 登录状态：Pinia + localStorage，Axios 自动带 Bearer token。
- 路由守卫：未登录访问 `/admin` 会跳转 `/login?redirect=...`；普通用户不能进入管理端。
- 查询页、管理端增删改目前是前端模拟，等后端 `journey`、`line`、`station`、`transfer` 接口完成后替换。
- 开发服务器通过 Vite 代理 `/api` → `http://127.0.0.1:8000`。

## Node 说明

本机 `node` 来自 ChatGPT.app，加载 Rollup 原生模块时会因签名校验失败；`scripts/dev.sh` 会自动优先使用 Codex 运行时的 Node。换到普通电脑后，脚本会回退到系统 `node`。
