"""Group 8: pluggable parsers + fluent query. Run: pytest tests/test_g8_extensible.py"""
import inspect

from logreader.merge import merge_sorted
from logreader.models import Level
from logreader.query import JsonLineParser, LogQuery, ParserRegistry, TextParser, default_registry
from logreader.reader import ReadStats, read_records

from conftest import at, rec


def test_json_parser():
    r = JsonLineParser().parse('{"ts":"2026-12-01T15:30:00+05:30","level":"warning","service":"auth","msg":"hi","user":"u1","n":3}', "a.jsonl", 4)
    assert r.ts == at(0)
    assert r.level is Level.WARN
    assert (r.service, r.message, r.source, r.line_no) == ("auth", "hi", "a.jsonl", 4)
    assert r.fields == {"user": "u1", "n": "3"}


def test_json_parser_missing_msg_is_empty():
    assert JsonLineParser().parse('{"ts":"2026-12-01T10:00:00Z","level":"INFO","service":"a"}').message == ""


def test_json_parser_bad_input_returns_none():
    p = JsonLineParser()
    for bad in ["{not json", "[1,2]", '"str"', "",
                '{"level":"INFO","service":"a"}',
                '{"ts":"yesterday","level":"INFO","service":"a"}',
                '{"ts":"2026-12-01T10:00:00Z","level":"LOUD","service":"a"}',
                '{"ts":"2026-12-01T10:00:00Z","level":"INFO"}',
                '{"ts":123,"level":"INFO","service":"a"}']:
        assert p.parse(bad) is None, bad


def test_registry_longest_suffix_wins():
    text, j, gz = TextParser(), JsonLineParser(), TextParser()
    reg = ParserRegistry(text).register(".gz", gz).register(".jsonl.gz", j)
    assert reg.for_path("logs/app.jsonl.gz") is j
    assert reg.for_path("logs/app.log.gz") is gz
    assert reg.for_path("logs/app.log") is text
    assert reg.for_path("dir.jsonl/app.log") is text, "match on the file NAME only"


def test_default_registry_reads_sample_jsonl(logs_dir):
    p = logs_dir / "auth.jsonl"
    reg = default_registry()
    assert isinstance(reg.for_path(p), JsonLineParser)
    st = ReadStats()
    recs = list(read_records(p, st, reg.for_path(p).parse))
    assert len(recs) == 200 and st.malformed == 1
    assert recs[0].fields["user"] == "u0"


def test_merge_text_and_json_together(logs_dir):
    reg = default_registry()
    paths = sorted(logs_dir.iterdir())
    merged = list(merge_sorted(read_records(p, None, reg.for_path(p).parse) for p in paths))
    assert len(merged) == 1401
    assert {r.service for r in merged} == {"web", "payments", "auth"}


RECS = [
    rec(0, Level.INFO, "web", "GET /a"),
    rec(10, Level.ERROR, "web", "DB Timeout"),
    rec(20, Level.WARN, "db", "slow query"),
    rec(30, Level.ERROR, "db", "timeout again"),
    rec(40, Level.FATAL, "pay", "disk full"),
]


def msgs(q):
    return [r.message for r in q]


def test_query_filters_compose():
    q = LogQuery(RECS)
    assert msgs(q.level_at_least(Level.ERROR)) == ["DB Timeout", "timeout again", "disk full"]
    assert msgs(q.service("db", "pay")) == ["slow query", "timeout again", "disk full"]
    assert msgs(q.contains("TIMEOUT")) == ["DB Timeout", "timeout again"]
    assert msgs(q.level_at_least(Level.WARN).service("db").contains("query")) == ["slow query"]
    assert msgs(q.where(lambda r: r.message.startswith("d"))) == ["disk full"]


def test_between_is_half_open():
    assert msgs(LogQuery(RECS).between(at(10), at(30))) == ["DB Timeout", "slow query"]


def test_query_is_immutable_and_reusable():
    base = LogQuery(RECS).level_at_least(Level.ERROR)
    narrower = base.service("db")
    assert base.count() == 3
    assert narrower.count() == 1
    assert base.count() == 3


def test_limit_and_laziness():
    pulled = []

    def source():
        for r in RECS:
            pulled.append(r)
            yield r

    q = LogQuery(source()).level_at_least(Level.ERROR).limit(1)
    assert pulled == [], "nothing runs until you iterate"
    it = iter(q)
    assert inspect.isgenerator(it) or hasattr(it, "__next__")
    assert msgs(it) == ["DB Timeout"]
    assert len(pulled) == 2, "stop pulling once the limit is reached"


def test_query_stats():
    st = LogQuery(RECS).level_at_least(Level.ERROR).stats()
    assert st.total == 3
    assert st.by_service == {"web": 1, "db": 1, "pay": 1}
