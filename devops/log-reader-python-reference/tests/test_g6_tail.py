"""Group 6: tail -f. Run: pytest tests/test_g6_tail.py

Tests drive Follower.poll() directly, so no sleeping or threads are needed (except the last test).
"""
import os
import threading
import time

from logreader.tail import Follower, follow


def append(p, data: bytes):
    with open(p, "ab") as f:
        f.write(data)


def test_starts_at_end_by_default(tmp_path):
    p = tmp_path / "app.log"
    p.write_bytes(b"old 1\nold 2\n")
    with Follower(p) as f:
        assert f.poll() == []
        append(p, b"new 1\nnew 2\n")
        assert f.poll() == ["new 1", "new 2"]
        assert f.poll() == []


def test_from_start(tmp_path):
    p = tmp_path / "app.log"
    p.write_bytes(b"old 1\nold 2\n")
    with Follower(p, from_start=True) as f:
        assert f.poll() == ["old 1", "old 2"]


def test_partial_line_waits_for_newline(tmp_path):
    p = tmp_path / "app.log"
    p.write_bytes(b"")
    with Follower(p) as f:
        f.poll()
        append(p, b"hel")
        assert f.poll() == []
        append(p, b"lo\r\nwor")
        assert f.poll() == ["hello"]
        append(p, b"ld\n")
        assert f.poll() == ["world"]


def test_multibyte_char_split_across_writes(tmp_path):
    p = tmp_path / "app.log"
    p.write_bytes(b"")
    rupee = "₹".encode()  # 3 bytes
    with Follower(p) as f:
        f.poll()
        append(p, b"pay " + rupee[:1])
        assert f.poll() == []
        append(p, rupee[1:] + b"100\n")
        assert f.poll() == ["pay ₹100"]


def test_truncation_restarts_from_zero(tmp_path):
    p = tmp_path / "app.log"
    p.write_bytes(b"a long first line\n")
    with Follower(p, from_start=True) as f:
        assert f.poll() == ["a long first line"]
        p.write_bytes(b"x\n")  # truncate + write (shorter than before)
        assert f.poll() == ["x"]


def test_rotation_drains_old_file_then_reads_new_one(tmp_path):
    p = tmp_path / "app.log"
    p.write_bytes(b"")
    with Follower(p) as f:
        f.poll()
        append(p, b"before rotate\n")
        assert f.poll() == ["before rotate"]
        append(p, b"written just before rename\n")
        os.rename(p, tmp_path / "app.log.1")
        assert f.poll() == []  # path missing between rename and create: keep waiting
        p.write_bytes(b"in new file\n")
        assert f.poll() == ["written just before rename", "in new file"]


def test_rotation_without_poll_in_between_loses_nothing(tmp_path):
    p = tmp_path / "app.log"
    p.write_bytes(b"")
    with Follower(p) as f:
        f.poll()
        append(p, b"old tail\n")
        os.rename(p, tmp_path / "app.log.1")
        p.write_bytes(b"new head\n")
        assert f.poll() == ["old tail", "new head"]


def test_missing_file_waits(tmp_path):
    p = tmp_path / "later.log"
    with Follower(p, from_start=True) as f:
        assert f.poll() == []
        p.write_bytes(b"hi\n")
        assert f.poll() == ["hi"]


def test_follow_generator_with_writer_thread(tmp_path):
    p = tmp_path / "app.log"
    p.write_bytes(b"")
    got: list[str] = []
    done = threading.Event()

    def writer():
        for i in range(5):
            time.sleep(0.02)
            append(p, f"line {i}\n".encode())

    t = threading.Thread(target=writer)
    deadline = time.monotonic() + 5
    gen = follow(p, poll_interval=0.01, stop=lambda: len(got) >= 5 or time.monotonic() > deadline)
    t.start()
    for ln in gen:
        got.append(ln)
    t.join()
    assert got == [f"line {i}" for i in range(5)]
