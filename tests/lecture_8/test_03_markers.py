"""Part 01 · Markers: our own labels, choosing tests with -m and -k, parametrize.

Our markers smoke and slow are registered in pyproject.toml
([tool.pytest.ini_options] markers = ...). Show them:
    uv run pytest --markers

Choose tests:
    uv run pytest tests/lecture_8/test_03_markers.py -m smoke -v
    uv run pytest tests/lecture_8/test_03_markers.py -m "not slow" -v
    uv run pytest tests/lecture_8/test_03_markers.py -k "discount and not zero" -v

A typo in a marker name is only a WARNING. Make it an error:
    uv run pytest tests/lecture_8 --strict-markers
"""
import time

import pytest


def discount(price: float, percent: int) -> float:
    """The code we test: price after a discount, rounded to cents."""
    if not 0 <= percent <= 100:
        raise ValueError("percent must be 0..100")
    return round(price * (100 - percent) / 100, 2)


@pytest.mark.smoke
def test_discount_ten_percent():
    assert discount(29.99, 10) == 26.99


@pytest.mark.slow
def test_discount_slow_check():
    time.sleep(2)  # pretend this test talks to a slow service
    assert discount(100, 50) == 50


# ids= gives each case a readable name in the output and in the report
@pytest.mark.parametrize(
    ("price", "percent", "expected"),
    [
        (100, 0, 100),
        (100, 100, 0),
        (9.99, 15, 8.49),
        # pytest.param: one case with its own mark
        # 2.675 is really 2.67499999… in a float, so round() gives 2.67
        pytest.param(2.675, 0, 2.68, marks=pytest.mark.xfail(reason="float rounding")),
    ],
    ids=["zero", "full", "fifteen", "float-trap"],
)
def test_discount_cases(price, percent, expected):
    assert discount(price, percent) == expected


@pytest.mark.parametrize("percent", [-1, 101])
def test_discount_rejects_bad_percent(percent):
    with pytest.raises(ValueError, match="0..100"):
        discount(10, percent)
