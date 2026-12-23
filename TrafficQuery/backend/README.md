# 城市地铁查询系统 · 后端

技术栈：FastAPI + SQLAlchemy 2.0 + PyMySQL + MySQL 8 + JWT。

## 运行环境

- conda 环境：`trafficquery`（Python 3.11）
- 激活：`conda activate trafficquery`
- 安装依赖：`pip install -r requirements.txt`

## 目录结构

```
backend/
├── app/
│   ├── main.py              # 应用入口
│   ├── core/                # 配置、安全、依赖、异常、统一响应
│   ├── db/                  # 引擎、Session、Base、初始化
│   ├── common/              # 枚举、分页
│   ├── models/              # 全部 ORM 模型（user/line/station/line_station/transfer/favorite/query_log）
│   ├── modules/             # 业务模块
│   │   ├── auth/            # 注册、登录、当前用户
│   │   ├── user/            # 用户资料与管理员用户管理
│   │   ├── station/         # 站点 CRUD
│   │   ├── transfer/        # 换乘站对维护
│   │   ├── favorite/        # 收藏
│   │   ├── line/            # 线路档案与站序（管理端，写）
│   │   ├── journey/         # 行程规划（用户端，只读 + 算法）
│   │   └── stats/           # 统计
│   └── scripts/             # CSV 导入、种子数据
├── tests/                   # pytest：认证、行程查询、管理端
└── requirements.txt
sql/
├── 01_schema.sql            # 建库建表
├── 02_seed.sql              # 种子数据
└── 03_views_indexes.sql     # 视图与索引
```

## line 与 journey 的区别

|            | `line` 线路档案                    | `journey` 行程规划                   |
| ---------- | ------------------------------------ | -------------------------------------- |
| 面向对象   | 管理员                               | 普通用户                               |
| 操作性质   | 写：增删改查、站序维护               | 读：查询与计算                         |
| 拥有的数据 | 线路表、线路站点表                   | 不拥有数据，只读 line/station/transfer |
| 核心逻辑   | 站序事务、穿梭框分配                 | 直达/换乘搜索、方案排序                |
| 典型接口   | `/lines`、`/lines/{id}/stations` | `/journeys/search`                   |
| 变更原因   | 线路或站点数据变了                   | 查询算法优化了                         |

一句话：**line 是“维护线路档案”，journey 是“算一次怎么走”**。两者权限、数据、变更原因都不同，所以拆成两个模块；journey 只依赖 line/station/transfer 的数据，不依赖它们的接口。

> `route` 这个名字容易和 FastAPI 的 `router` 混淆，已改名为 `journey`。`router.py` 仍是每个模块的 FastAPI 路由文件，这是框架约定，保留。

## 模块职责

| 模块     | 职责                             | 分层                                             |
| -------- | -------------------------------- | ------------------------------------------------ |
| auth     | 注册、登录、JWT、当前用户        | router / service / schema                        |
| user     | 个人资料、禁用、重置密码         | router / service / model / schema                |
| station  | 站点 CRUD、模糊搜索              | router / service / model / schema                |
| transfer | 换乘站对维护（含步行换乘）       | router / service / model / schema                |
| favorite | 收藏 / 取消 / 我的收藏           | router / service / model / schema                |
| line     | 线路 CRUD、分配站点、站序事务    | router / service / repository / model / schema   |
| journey  | 直达 / 一次 / 两次换乘查询与排序 | router / service / repository / schema + planner |
| stats    | 热门查询、线路站数、换乘统计     | router / service / repository / schema           |

## 模型为什么集中放

7 张表互相有外键（line_station 关联 line/station，transfer 两次关联 station），`relationship()` 跨模块引用时容易循环导入；集中到 `app/models/` 后：

- 一个地方看全表结构，导出 DDL / 画 ER 图方便；
- `Base.metadata` 一次注册完整，`create_all()` 和 Alembic 都省心；
- 模块里只留 router/service/schema/repository，职责更纯。

如果某个模块完全独立、表也独立，再把它拆回模块内也不迟。

## 分层规则

1. 依赖方向单向：`router → service → repository → model`。
2. 模块之间只通过 service 调用，不互相 import router，避免循环依赖。
3. 事务放在 service（例如“建线路 + 写站序”必须同一事务）。
4. `journey/planner.py` 只做纯算法（输入站序与换乘数据，输出方案），不碰 HTTP 和 Session，便于单测。

## 模型与 DDL

`app/models/` 已实现 7 张表的 ORM 模型：

| 模型        | 表           | 关键点                           |
| ----------- | ------------ | -------------------------------- |
| User        | user         | 角色、状态；用户名唯一           |
| Line        | line         | 线路名称唯一；级联删除站序与收藏 |
| Station     | station      | 父子站自关联；站名索引           |
| LineStation | line_station | 方向 + 站序；两条联合唯一约束    |
| Transfer    | transfer     | 站对唯一；禁止自环；支持出站换乘 |
| Favorite    | favorite     | 用户 + 线路联合主键              |
| QueryLog    | query_log    | 用户可空；起点/终点索引          |

DDL 由模型自动导出，不要手写：

```bash
conda activate trafficquery
cd backend
python -m app.scripts.export_ddl
```

输出到 `sql/01_schema.sql`（7 张表 + 6 个索引）。

## 初始化数据库

```bash
conda activate trafficquery
cd backend
python -m app.scripts.apply_schema   # 执行 sql/01_schema.sql 建库建表
python -m app.scripts.seed           # 写入默认管理员
```

已有数据库增加“站点管理”能力时执行一次增量迁移（可重复执行）：

```bash
cd backend
python -m app.scripts.migrate_station_management
```

迁移会为站点增加启用/停用状态，并为查询历史和收藏增加站名快照，使站点物理删除后历史记录仍可展示。

启用站点数据变更日志（可重复执行）：

```bash
cd backend
python -m app.scripts.migrate_station_change_log
```

该迁移会创建 `station_change_log` 表，并在 `station` 表上创建新增、更新、删除三个触发器。注意：`sql/02_seed.sql` 会重建 `station` 表，执行全量 seed 后需要重新运行此迁移以恢复触发器。

启用用户、线路、线路站点和换乘数据变更日志（可重复执行）：

```bash
cd backend
python -m app.scripts.migrate_admin_change_logs
```

该迁移会创建 `user_change_log`、`line_change_log`、`line_station_change_log`、`transfer_change_log` 四张日志表，并为对应业务表创建 12 个触发器。日志只记录数据变化，不记录管理员身份；用户密码只记录是否发生变化，不保存 `password_hash`。

执行 `sql/02_seed.sql` 全量初始化后，重新运行以上两个迁移脚本即可恢复触发器。

默认管理员：`admin / admin123`（BCrypt 哈希存储，role=1）。

## 认证接口

| 方法 | 路径               | 说明                           |
| ---- | ------------------ | ------------------------------ |
| POST | `/auth/register` | 注册普通用户，返回用户信息     |
| POST | `/auth/login`    | 登录，返回 JWT 与用户信息      |
| GET  | `/auth/me`       | 根据 Bearer token 返回当前用户 |

启动后端：

```bash
uvicorn app.main:app --reload
```

接口文档：[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## 下一步

1. 前端登录/注册页 + 路由守卫。
2. 生成 5~7 条线路的 CSV 种子数据。
3. 实现 `journey/planner.py` 的直达与换乘搜索。
4. 实现线路、站点、换乘管理接口。



1号线 #0366A6   2号线 #E99CC4   3号线 #DCB966   4号线 #B9D500
5号线 #A31F26   6号线 #077734   7号线 #EE7602   8号线 #99AFAD
11号线 #FDD302  12号线 #049DD4  16号线 #C2446A  19号线 #02AB83
阳逻线 #B6027E
