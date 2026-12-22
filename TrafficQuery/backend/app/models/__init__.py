"""模型包：集中定义并导出全部 ORM 模型，保证 metadata 完整注册。"""

from app.models.favorite_plan import FavoritePlan
from app.models.line import Line
from app.models.line_station import LineStation
from app.models.query_log import QueryLog
from app.models.station import Station
from app.models.transfer import Transfer
from app.models.user import User

__all__ = [
    "User",
    "Line",
    "Station",
    "LineStation",
    "Transfer",
    "FavoritePlan",
    "QueryLog",
]
