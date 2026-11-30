# Playwright Lectures

Example tests from the Playwright course, one package per lecture. Python, pytest, Playwright and uv.

## Start

Requires Python 3.14 or newer and [uv](tests/lecture_2/SETUP-UV.md).

```bash
uv sync
uv run playwright install chromium
```

## Lectures

| Package | Topic | Details |
|---|---|---|
| `tests/lecture_2` | First tests, test cases, uv setup | [SETUP-UV.md](tests/lecture_2/SETUP-UV.md), [test-cases.xlsx](tests/lecture_2/test-cases.xlsx) |
| `tests/lecture_3` | From one test to a test suite | [Lecture 3/README](tests/lecture_3/README.md), [Locators explained](playwright-locators.md) |
| `tests/lecture_4` | Playwright in action | [Lecture 4/README](tests/lecture_4/README.md) |
| `tests/lecture_5` | Tricky UI | [Lecture 5/README](tests/lecture_5/README.md) |
| `tests/lecture_6` | Inside the browser | [Lecture 6/README](tests/lecture_6/README.md), [Codegen](tests/lecture_6/CODEGEN.md), [Trace Viewer](tests/lecture_6/TRACE.md) |
| `tests/lecture_8` | pytest in depth and Allure reports | [Lecture 8/README](tests/lecture_8/README.md), [allure_tool.py](allure_tool.py) |
| `tests/lecture_9` | API tests: requests | [Lecture 9/README](tests/lecture_9/README.md) |

## Run

```bash
uv run pytest                                      # everything
uv run pytest tests/lecture_4 -v                   # one lecture
uv run pytest tests/lecture_5/test_01_iframes.py   # one file
uv run pytest --lf                                 # only the tests that failed last time
uv run pytest tests/lecture_9 -v                   # API tests, no browser
```

The browser window is visible by default (`--headed` in `pyproject.toml`).
Fixtures shared by all lectures are in `conftest.py`.
Allure report (lecture 8, needs Java):

```bash
uv run pytest tests/lecture_8 --alluredir=allure-results --clean-alluredir
uv run python allure_tool.py serve
```

The browser window is visible by default (`--headed` in `pyproject.toml`).
Fixtures shared by all lectures are in `conftest.py`.
