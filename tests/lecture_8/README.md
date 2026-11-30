# Lecture 8 · pytest in Depth and Allure Reports — examples

Every example from the lecture 8 slides. **All commands for the lecture, part by part: [COMMANDS.md](COMMANDS.md).**
Classroom computers first:
`$env:Path += ";C:\Users\student\AppData\Roaming\Python\Scripts"`

```powershell
uv sync                                                    # new plugins: allure-pytest, xdist, rerunfailures, timeout
uv run pytest tests/lecture_8 -v                           # all examples
uv run pytest tests/lecture_8 --collect-only -q            # what pytest finds, without running
uv run pytest tests/lecture_8 -m smoke                     # only tests marked smoke
uv run pytest tests/lecture_8 -n 4                         # 4 workers (pytest-xdist)
uv run pytest -c tests/lecture_8/pytest-example.ini        # the same settings from an INI file
```

## Allure in 3 commands

Allure needs **Java 8+** (`java -version`).

```powershell
uv run python allure_tool.py install                                          # once: downloads Allure into .allure/
uv run pytest tests/lecture_8 --alluredir=allure-results --clean-alluredir    # 1. tests write raw results
uv run python allure_tool.py serve                                            # 2. build the report and open it
```

`uv run python allure_tool.py generate` writes a static report to `allure-report/` and keeps the history
(trends) for the next run; open it with `uv run python allure_tool.py open`.

## Red demos

Some tests fail ON PURPOSE (failed, error, timeout, screenshot on failure). They are skipped by default.

```powershell
$env:LECTURE8_FAIL = "1"
uv run pytest tests/lecture_8 --alluredir=allure-results --clean-alluredir
uv run python allure_tool.py serve
Remove-Item Env:LECTURE8_FAIL
```

## Slide → file

| Part · slides | File |
|---|---|
| 01 Discovery · life of a test · results | `test_01_lifecycle.py` |
| 01 Fixtures: scope, yield, built-in fixtures | `test_02_fixtures.py`, `conftest.py` |
| 01 Markers, `-m`, `-k`, parametrize, `pytest.param` | `test_03_markers.py` |
| 01 One hook: `pytest_runtest_makereport` | `conftest.py` |
| 01 Before / after like TestNG (`@BeforeClass`, `@BeforeMethod` …) | `before_after/` (see its README.md) |
| 02 INI file vs `pyproject.toml` | `pytest-example.ini`, `../../pyproject.toml` |
| 03 Plugins live: xdist, rerunfailures, timeout | `test_04_plugins.py` |
| 04 How Allure works · install · run | `../../allure_tool.py` |
| 05 Steps (`with` and `@allure.step`) | `test_05_allure_steps.py`, `pages/saucedemo.py` |
| 05 Title, description, severity, tags, Behaviors, links | `test_06_allure_metadata.py` |
| 05 Parameters (MASKED, HIDDEN), dynamic title | `test_07_allure_parameters.py` |
| 05 Attachments: screenshot, text, JSON, HTML, file, trace | `test_08_allure_attachments.py` |
| 05 Screenshot on failure · environment · categories | `conftest.py`, `categories.json` |

## pytest settings: where they live

pytest looks for the FIRST of these files, in this order (pytest 9):
`pytest.toml` → `.pytest.toml` → `pytest.ini` → `.pytest.ini` → `pyproject.toml` → `tox.ini` → `setup.cfg`.

| File | Section | Values |
|---|---|---|
| `pytest.toml` (pytest 9) | `[pytest]` | real TOML types |
| `pytest.ini` | `[pytest]` | text only; wins over `pyproject.toml`, even when empty |
| `pyproject.toml` | `[tool.pytest.ini_options]` | the same keys, TOML lists and strings |
| `pyproject.toml` (pytest 9) | `[tool.pytest]` | real TOML types (lists, numbers, true/false); do not mix with `ini_options` |
| `tox.ini`, `setup.cfg` | `[pytest]`, `[tool:pytest]` | old projects |

Use **one** file. In a uv project that is `pyproject.toml`.

## Allure cheat sheet

| Want in the report | Code |
|---|---|
| steps | `with allure.step("…"):`, `@allure.step("Log in as '{username}'")` |
| name and text | `@allure.title`, `@allure.description`, `allure.dynamic.title(...)` |
| importance | `@allure.severity(Severity.CRITICAL)`, `@allure.tag("smoke")` |
| Behaviors tree | `@allure.epic`, `@allure.feature`, `@allure.story` |
| links | `@allure.link`, `@allure.issue`, `@allure.testcase` |
| parameters | `parametrize` (automatic), `allure.dynamic.parameter(..., mode=ParameterMode.MASKED)` |
| attachments | `allure.attach(data, name, attachment_type)`, `allure.attach.file(path, ...)` |
| screenshot on failure | hook in `conftest.py` |
| Environment, Categories | `environment.properties`, `categories.json` (written by `conftest.py`) |

The tests use saucedemo.com. If the site is slow, run the failed tests again: `uv run pytest --lf`.
