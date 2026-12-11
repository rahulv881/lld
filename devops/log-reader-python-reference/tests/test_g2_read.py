"""Group 2: reading many files lazily. Run: pytest tests/test_g2_read.py"""
import gzip
import inspect

from logreader.models import Level
from logreader.reader import ReadStats, expand_paths, iter_lines, read_many, read_records

from conftest import line


def test_expand_paths_glob_dir_and_file(tmp_path):
    (tmp_path / "a.log").write_text("")
    (tmp_path / "b.log.gz").write_bytes(gzip.compress(b""))
    (tmp_path / "notes.txt").write_text("")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "c.log").write_text("")
    assert expand_paths([tmp_path / "*.log*"]) == [tmp_path / "a.log", tmp_path / "b.log.gz"]
    assert expand_paths([str(tmp_path / "**" / "*.log")]) == [tmp_path / "a.log", sub / "c.log"]
    # a directory = files directly inside it, not sub-directories themselves
    assert expand_paths([tmp_path]) == [tmp_path / "a.log", tmp_path / "b.log.gz", tmp_path / "notes.txt"]
    # duplicates removed, result sorted
    assert expand_paths([tmp_path / "a.log", tmp_path / "*.log"]) == [tmp_path / "a.log"]
    assert expand_paths([tmp_path / "nothing-*.log"]) == []


def test_iter_lines_is_lazy_and_numbers_from_one(tmp_path):
    p = tmp_path / "a.log"
    p.write_text("x\ny\n")
    it = iter_lines(p)
    assert inspect.isgenerator(it), "use a generator, do not read the whole file"
    assert list(it) == [(1, "x\n"), (2, "y\n")]


def test_gzip_is_transparent(tmp_path):
    p = tmp_path / "a.log.gz"
    with gzip.open(p, "wt", encoding="utf-8") as f:
        f.write(line(0) + line(1, "ERROR"))
    recs = list(read_records(p))
    assert [r.level for r in recs] == [Level.INFO, Level.ERROR]
    assert recs[1].source == str(p) and recs[1].line_no == 2


def test_invalid_utf8_does_not_crash(tmp_path):
    p = tmp_path / "a.log"
    p.write_bytes(line(0, message="bad \xff byte").encode("latin-1") + line(1).encode())
    recs = list(read_records(p))
    assert len(recs) == 2
    assert recs[0].message.startswith("bad ")


def test_stack_trace_lines_attach_to_previous_record(tmp_path):
    p = tmp_path / "a.log"
    p.write_text(
        line(0, "ERROR", message="boom")
        + "    Traceback (most recent call last):\n"
        + "\tFile x.py, line 1\n"
        + line(1, message="after")
    )
    st = ReadStats()
    recs = list(read_records(p, st))
    assert [r.message for r in recs] == ["boom", "after"]
    assert recs[0].extra == ("    Traceback (most recent call last):", "\tFile x.py, line 1")
    assert recs[1].extra == ()
    assert recs[1].line_no == 4
    assert (st.records, st.continuation, st.malformed, st.lines) == (2, 2, 0, 4)


def test_trailing_stack_trace_on_last_record(tmp_path):
    p = tmp_path / "a.log"
    p.write_text(line(0, "ERROR") + "    at end\n")
    (r,) = list(read_records(p))
    assert r.extra == ("    at end",)


def test_malformed_and_blank_lines(tmp_path):
    p = tmp_path / "a.log"
    p.write_text("    orphan continuation\n" + line(0) + "\n" + "garbage\n" + line(1))
    st = ReadStats()
    recs = list(read_records(p, st))
    assert len(recs) == 2
    assert st.malformed == 2, "orphan continuation + garbage; the blank line is NOT malformed"
    assert st.malformed_samples == [(str(p), 1), (str(p), 4)]


def test_malformed_samples_are_capped(tmp_path):
    p = tmp_path / "a.log"
    p.write_text("bad\n" * 50)
    st = ReadStats()
    assert list(read_records(p, st)) == []
    assert st.malformed == 50
    assert len(st.malformed_samples) == 5


def test_read_many_is_file_after_file_with_shared_stats(tmp_path):
    a, b = tmp_path / "a.log", tmp_path / "b.log"
    a.write_text(line(10, message="a1") + "junk\n")
    b.write_text(line(0, message="b1"))
    st = ReadStats()
    it = read_many([a, b], st)
    assert inspect.isgenerator(it)
    assert [r.message for r in it] == ["a1", "b1"]
    assert (st.files, st.records, st.malformed) == (2, 2, 1)


def test_sample_logs(logs_dir):
    st = ReadStats()
    recs = list(read_many(expand_paths([logs_dir / "*.log*"]), st))
    assert st.files == 3
    assert st.records == len(recs) == 1201
    assert st.malformed == 3
    assert any(r.extra for r in recs)
