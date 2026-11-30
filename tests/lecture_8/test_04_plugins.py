"""Part 03 · Plugins we use live: pytest-xdist, pytest-rerunfailures, pytest-timeout.

Installed with uv (see pyproject.toml); pytest loads them by itself.
The header of every run lists them:  plugins: xdist-…, rerunfailures-…, timeout-…

pytest-xdist — run tests in parallel:
    uv run pytest tests/lecture_8/test_04_plugins.py -k parallel            # about 4 s
    uv run pytest tests/lecture_8/test_04_plugins.py -k parallel -n 4       # about 1 s
    uv run pytest tests/lecture_8 -n auto --dist loadfile                   # one file per worker

pytest-rerunfailures — run a failed test again:
    uv run pytest tests/lecture_8/test_04_plugins.py -k flaky -v           # see RERUN
    uv run pytest tests/lecture_8 --reruns 2 --reruns-delay 1              # for every test

pytest-timeout — stop a test that hangs:
    uv run pytest tests/lecture_8 --timeout 60
    $env:LECTURE8_FAIL = "1"; uv run pytest tests/lecture_8/test_04_plugins.py -k hangs
"""
import os
import time

import pytest

SHOW_FAILURES = os.getenv("LECTURE8_FAIL") == "1"


# ---------------------------------------------------------------- pytest-xdist
@pytest.mark.slow
@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_parallel(n, worker_id):
    """worker_id comes from pytest-xdist: "gw0", "gw1", … or "master" without -n."""
    print(f"case {n} runs on {worker_id}")
    time.sleep(1)
    assert n > 0


# ---------------------------------------------------------------- pytest-rerunfailures
ATTEMPTS = {"count": 0}


@pytest.mark.flaky(reruns=2)
def test_flaky_passes_on_second_try():
    """Fails the first time, passes the second time.

    In real life: a slow site, an animation, a network hiccup.
    A rerun hides the problem — find the reason, do not only rerun!
    (Every xdist worker has its own counter, so run it without -n.)
    """
    ATTEMPTS["count"] += 1
    assert ATTEMPTS["count"] >= 2, f"attempt {ATTEMPTS['count']} failed"


# ---------------------------------------------------------------- pytest-timeout
@pytest.mark.timeout(3)
def test_fast_enough():
    time.sleep(1)
    assert True


@pytest.mark.skipif(not SHOW_FAILURES, reason="set LECTURE8_FAIL=1 to see it")
@pytest.mark.timeout(2)
def test_hangs():
    """Without a timeout this test would wait 10 minutes. With it: FAILED after 2 s."""
    time.sleep(600)
