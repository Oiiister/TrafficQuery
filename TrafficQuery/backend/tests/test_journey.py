"""行程查询用例：停用站经过、起终点与换乘约束。"""

from app.modules.journey.planner import search
from app.modules.journey.repository import Network


def _line_network() -> Network:
    return Network(
        line_name={1: "1号线"},
        station_name={1: "A", 2: "B", 3: "C"},
        station_id_by_name={"A": 1, "B": 2, "C": 3},
        station_lines={1: [1], 2: [1], 3: [1]},
        ride={
            (1, 1): [2],
            (2, 1): [1, 3],
            (3, 1): [2],
        },
    )


def test_disabled_station_can_be_passed_through():
    net = _line_network()
    net.disabled_stations.add(2)

    plans = search(net, 1, 3, max_transfers=0, limit=3)

    assert plans
    assert [step.to_station for step in plans[0].steps if step.kind == "ride"] == [2, 3]


def test_disabled_station_can_be_start_or_end():
    net = _line_network()
    net.disabled_stations.add(2)

    assert search(net, 1, 2, max_transfers=0, limit=3)
    assert search(net, 2, 3, max_transfers=0, limit=3)


def _transfer_network() -> Network:
    return Network(
        line_name={1: "1号线", 2: "2号线"},
        station_name={1: "A", 2: "B", 3: "C", 4: "D", 5: "E"},
        station_id_by_name={"A": 1, "B": 2, "C": 3, "D": 4, "E": 5},
        station_lines={1: [1], 2: [1, 2], 3: [1], 4: [2], 5: [2]},
        ride={
            (1, 1): [2],
            (2, 1): [1, 3],
            (3, 1): [2],
            (4, 2): [2],
            (2, 2): [4, 5],
            (5, 2): [2],
        },
    )


def test_transfer_is_forbidden_at_disabled_station():
    net = _transfer_network()
    net.disabled_stations.add(2)

    assert search(net, 1, 5, max_transfers=2, limit=3) == []


def test_transfer_is_available_after_station_enabled():
    net = _transfer_network()

    plans = search(net, 1, 5, max_transfers=2, limit=3)

    assert plans
    assert plans[0].transfers == 1
    assert any(step.kind == "transfer_same" for step in plans[0].steps)


def test_no_same_station_transfer_at_origin():
    net = _transfer_network()

    plans = search(net, 2, 3, max_transfers=2, limit=3)

    assert plans
    assert all(
        not (plan.steps and plan.steps[0].kind == "transfer_same")
        for plan in plans
    )


def _same_end_state_alternative_network() -> Network:
    return Network(
        line_name={1: "1号线", 2: "2号线"},
        station_name={1: "A", 2: "B", 3: "C", 4: "D"},
        station_id_by_name={"A": 1, "B": 2, "C": 3, "D": 4},
        station_lines={1: [1], 2: [1, 2], 3: [1, 2], 4: [2]},
        ride={
            (1, 1): [2],
            (2, 1): [1, 3],
            (3, 1): [2],
            (2, 2): [3],
            (3, 2): [2, 4],
            (4, 2): [3],
        },
    )


def test_same_end_state_keeps_alternative_transfer_station():
    net = _same_end_state_alternative_network()

    plans = search(net, 1, 4, max_transfers=1, limit=5)

    assert len(plans) == 2
    transfer_stations = {
        step.from_station
        for plan in plans
        for step in plan.steps
        if step.kind == "transfer_same"
    }
    assert transfer_stations == {2, 3}
