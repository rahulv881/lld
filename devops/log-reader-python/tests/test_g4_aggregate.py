"""Group 4: single-pass aggregation. Run: pytest tests/test_g4_aggregate.py"""
from logreader.aggregate import LogStats, normalize_message
from logreader.models import Level
from logreader.reader import read_many

from conftest import at, rec

E = Level.ERROR


def test_normalize_message():
    assert normalize_message("Charge failed req=9f3a2b1c amount=120") == "Charge failed req=<ID> amount=<N>"
    assert normalize_message("DB timeout after 30ms") == "DB timeout after <N>ms"
    assert normalize_message("id DEADBEEF01 and abc") == "id <ID> and abc"
    assert normalize_message("short hex abc123") == "short hex abc<N>"
    assert normalize_message("no numbers") == "no numbers"


def test_counts_and_time_range():
    st = LogStats().add_all([rec(5, Level.INFO, "web"), rec(1, E, "db"), rec(9, E, "web")])
    assert st.total == 3
    assert st.by_level == {Level.INFO: 1, E: 2}
    assert st.by_service == {"web": 2, "db": 1}
    assert (st.first_ts, st.last_ts) == (at(1), at(9))


def test_does_not_keep_records():
    st = LogStats().add_all(rec(i) for i in range(100))
    assert not any(isinstance(v, list) and len(v) == 100 for v in vars(st).values())


def test_top_errors_normalized_and_tie_broken_by_message():
    msgs = ["timeout 1", "timeout 2", "timeout 3", "zeta", "zeta", "alpha", "alpha", "beta"]
    st = LogStats().add_all(rec(i, E, message=m) for i, m in enumerate(msgs))
    st.add(rec(99, Level.WARN, message="alpha"))  # WARN is not an error
    assert st.top_errors(3) == [("timeout <N>", 3), ("alpha", 2), ("zeta", 2)]
    assert st.top_errors(10)[-1] == ("beta", 1)
    assert st.top_errors(0) == []


def test_fatal_counts_as_error():
    st = LogStats().add_all([rec(0, Level.FATAL, message="disk full")])
    assert st.top_errors(1) == [("disk full", 1)]


def test_errors_per_minute_and_busiest():
    st = LogStats()
    assert st.busiest_minute() is None
    st.add_all([rec(0, E), rec(59.999, E), rec(60, E), rec(61, E), rec(125, E), rec(30, Level.INFO)])
    assert st.errors_per_minute == {at(0): 2, at(60): 2, at(120): 1}
    assert st.busiest_minute() == (at(0), 2), "tie -> earliest minute"


def test_latency_percentile_nearest_rank():
    st = LogStats()
    for i, v in enumerate([50, 10, 40, 20, 30, 100, 90, 80, 70, 60]):
        st.add(rec(i, service="pay", latency_ms=str(v)))
    st.add(rec(20, service="pay", latency_ms="n/a"))  # ignored
    st.add(rec(21, service="web"))                     # no field
    assert st.latency_percentile("pay", 50) == 50
    assert st.latency_percentile("pay", 90) == 90
    assert st.latency_percentile("pay", 95) == 100
    assert st.latency_percentile("pay", 100) == 100
    assert st.latency_percentile("pay", 0) == 10
    assert st.latency_percentile("web", 50) is None
    assert st.latency_percentile("nope", 50) is None


def test_merge_equals_single_pass_and_does_not_mutate():
    a_recs = [rec(10, E, "web", "x 1", latency_ms="5"), rec(70, Level.INFO, "db")]
    b_recs = [rec(5, E, "db", "x 2", latency_ms="7"), rec(80, E, "web", "y")]
    a, b = LogStats().add_all(a_recs), LogStats().add_all(b_recs)
    m = a.merge(b)
    whole = LogStats().add_all(a_recs + b_recs)
    assert m.total == whole.total == 4
    assert m.by_level == whole.by_level and m.by_service == whole.by_service
    assert m.top_errors(5) == whole.top_errors(5)
    assert m.errors_per_minute == whole.errors_per_minute
    assert (m.first_ts, m.last_ts) == (at(5), at(80))
    assert sorted(m.latencies["web"] + m.latencies["db"]) == [5, 7]
    assert a.total == 2 and b.total == 2
    assert LogStats().merge(LogStats()).first_ts is None


def test_sample_logs(logs_dir):
    st = LogStats().add_all(read_many(sorted(logs_dir.glob("*.log*"))))
    assert st.total == 1201
    assert st.by_service == {"web": 801, "payments": 400}
    assert st.top_errors(1)[0][0] == "NullPointer in CartController line <N>"
    assert st.latency_percentile("payments", 50) is not None
