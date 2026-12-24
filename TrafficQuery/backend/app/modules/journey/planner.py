"""纯算法：分层 Dijkstra（换乘次数单独成层），可产出多条备选方案。

状态：(station_id, line_id, 已换乘次数, 上一步是否换乘)
边：
  ① 同线相邻站      代价 (2 分钟, 1 站, 0 次换乘)
  ② 同站换乘        代价 (3 分钟, 0 站, 1 次换乘)
  ③ 出站虚拟换乘    代价 (walk_minutes, 0 站, 1 次换乘)
比较按 (总分钟, 总站数, 换乘次数) 字典序，因此一次搜索同时得到
“时间最短 / 站数最少 / 换乘最少”意义下的最优解。

“上一步是否换乘”这一位用来禁止“换乘后不坐车又换回去”的无意义方案。
每个状态保留少量非最优标签，以输出换乘站不同但终点状态相同的备选方案。
"""

import heapq
from dataclasses import dataclass, field

from app.modules.journey.repository import Network

STOP_MINUTES = 2
SAME_STATION_TRANSFER_MINUTES = 3

RIDE = 0
TRANSFER = 1


@dataclass
class Step:
    kind: str  # ride | transfer_same | transfer_walk
    from_station: int
    to_station: int
    line_id: int
    minutes: int
    stops: int = 0
    walk_minutes: int = 0


@dataclass
class Plan:
    minutes: int
    stops: int
    transfers: int
    steps: list[Step] = field(default_factory=list)

    @property
    def signature(self) -> tuple:
        return tuple((s.kind, s.line_id, s.from_station, s.to_station) for s in self.steps)


MAX_LABELS_PER_STATE = 5


def search(
    net: Network,
    from_station: int,
    to_station: int,
    max_transfers: int = 2,
    limit: int = 3,
) -> list[Plan]:
    """返回不超过 limit 条方案，按 (分钟, 站数, 换乘次数) 升序。

    每个 (站点, 线路, 换乘次数, 上一步状态) 最多保留若干条非最优标签，
    以保留“终点线路相同、换乘次数相同但换乘站不同”的备选路线。
    """
    if from_station == to_station:
        return []

    start_lines = net.station_lines.get(from_station, [])
    if not start_lines or to_station not in net.station_lines:
        return []

    # label_id -> (state_key, cost, prev_label_id, step)
    labels: dict[int, tuple[tuple, tuple[int, int, int], int | None, Step | None]] = {}
    # state_key -> 当前保留的 [(cost, label_id)]，按 cost 升序
    state_labels: dict[tuple, list[tuple[tuple[int, int, int], int]]] = {}
    active: dict[int, bool] = {}
    heap: list = []
    next_label_id = 0

    def is_cycle(key, prev_label_id):
        # 同一线路绕回同一站点视为环路（转换乘标记不同也算重复）。
        station_line = (key[0], key[1])
        current = prev_label_id
        while current is not None:
            prev_key, _, current_prev, _ = labels[current]
            if (prev_key[0], prev_key[1]) == station_line:
                return True
            current = current_prev
        return False

    def push(key, cost, prev_label_id, step):
        nonlocal next_label_id
        if is_cycle(key, prev_label_id):
            return
        kept = state_labels.setdefault(key, [])
        # 同一状态只保留代价最小的最多 MAX_LABELS_PER_STATE 条标签。
        if len(kept) >= MAX_LABELS_PER_STATE and cost >= kept[-1][0]:
            return

        label_id = next_label_id
        next_label_id += 1
        labels[label_id] = (key, cost, prev_label_id, step)
        active[label_id] = True
        kept.append((cost, label_id))
        kept.sort(key=lambda item: item[0])
        while len(kept) > MAX_LABELS_PER_STATE:
            _, removed_id = kept.pop()
            active[removed_id] = False
        heapq.heappush(heap, (cost[0], cost[1], cost[2], label_id))

    for line_id in start_lines:
        push((from_station, line_id, 0, RIDE), (0, 0, 0), None, None)

    def backtrack(label_id) -> list[Step]:
        steps: list[Step] = []
        current = label_id
        while current is not None:
            _, _, prev_label_id, step = labels[current]
            if step is not None:
                steps.append(step)
            current = prev_label_id
        steps.reverse()
        return steps

    plans: list[Plan] = []
    seen: set[tuple] = set()

    while heap:
        minutes, stops, used, label_id = heapq.heappop(heap)
        if not active.get(label_id):
            continue
        key, cost, _, _ = labels[label_id]
        if cost != (minutes, stops, used):
            continue

        station, line_id, t, last = key

        if station == to_station:
            plan = Plan(
                minutes=minutes,
                stops=stops,
                transfers=used,
                steps=backtrack(label_id),
            )
            if plan.signature not in seen:
                seen.add(plan.signature)
                plans.append(plan)
                if len(plans) >= limit:
                    break
            continue

        # ① 同线前进（任何时候都允许，且把“上一步”重置为乘车）
        for nxt in net.ride.get((station, line_id), []):
            step = Step("ride", station, nxt, line_id, STOP_MINUTES, stops=1)
            push(
                (nxt, line_id, t, RIDE),
                (minutes + STOP_MINUTES, stops + 1, used),
                label_id,
                step,
            )

        # 刚换过乘就必须先坐车，否则会出现“下车换线再换回来”这种废方案
        if last == TRANSFER or t >= max_transfers:
            continue

        # 停用站允许乘车经过，也允许作为起终点，但不能作为中途换乘点
        if station in net.disabled_stations:
            continue

        # 起点已直接初始化所有经过线路，不能在起点再生成无意义的同站换乘
        if station != from_station:
            # ② 同站换乘
            for other in net.station_lines.get(station, []):
                if other == line_id:
                    continue
                step = Step(
                    "transfer_same",
                    station,
                    station,
                    other,
                    SAME_STATION_TRANSFER_MINUTES,
                )
                push(
                    (station, other, t + 1, TRANSFER),
                    (minutes + SAME_STATION_TRANSFER_MINUTES, stops, used + 1),
                    label_id,
                    step,
                )

        # ③ 出站虚拟换乘
        for target, walk in net.walk_transfer.get(station, []):
            if target in net.disabled_stations:
                continue
            for other in net.station_lines.get(target, []):
                if other == line_id:
                    continue
                step = Step(
                    "transfer_walk",
                    station,
                    target,
                    other,
                    walk,
                    walk_minutes=walk,
                )
                push(
                    (target, other, t + 1, TRANSFER),
                    (minutes + walk, stops, used + 1),
                    label_id,
                    step,
                )

    return plans
