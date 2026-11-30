# Lecture 8 · commands to run in class

All commands run from the project root (`lecture-3-playwright`) in PowerShell.
Browser tests open a window (`--headed` is in `pyproject.toml`).

## 0 · Before the lecture (once)

```powershell
$env:Path += ";C:\Users\student\AppData\Roaming\Python\Scripts"   # classroom computers
uv sync                                    # installs allure-pytest, xdist, rerunfailures, timeout
uv run playwright install chromium
java -version                              # Allure needs Java 8+
uv run python allure_tool.py install       # downloads Allure into .allure/
uv run pytest tests/lecture_8 -q           # warm-up: everything green, red demos skipped
```

## Flags you will use most

| Flag | What it does |
|---|---|
| `-v` / `-q` | more / less output |
| `-s` | show `print()` (needed for the before/after order) |
| `-rA` | a short line for EVERY result at the end |
| `-k "text"` | only tests whose name matches |
| `-m smoke` | only tests with this marker |
| `-x` | stop at the first failure |
| `--lf` | run only the tests that failed last time |
| `--collect-only -q` | show what pytest finds, run nothing |
| `--setup-show` | draw every fixture SETUP / TEARDOWN |
| `--durations 5` | the 5 slowest tests |
| `-n 4` | 4 workers in parallel (pytest-xdist) |
| `-c file.ini` | take the settings from this file |

## 01 · How pytest works

```powershell
uv run pytest tests/lecture_8/test_01_lifecycle.py --collect-only -q     # discovery
uv run pytest tests/lecture_8/test_01_lifecycle.py -v -rA                # every result type
uv run pytest tests/lecture_8/test_02_fixtures.py -v -s                  # fixture scopes
uv run pytest tests/lecture_8/test_02_fixtures.py --setup-show
uv run pytest --markers                                                  # our markers are listed
uv run pytest tests/lecture_8/test_03_markers.py -m smoke -v
uv run pytest tests/lecture_8/test_03_markers.py -m "not slow" -v
uv run pytest tests/lecture_8/test_03_markers.py -k "discount and not zero" -v
```

## 01 · Before / after like TestNG (`before_after/`)

```powershell
uv run pytest tests/lecture_8/before_after -s -v                          # the whole order
uv run pytest tests/lecture_8/before_after/test_01_xunit_style.py -s -v   # setup_class, setup_method
uv run pytest tests/lecture_8/before_after/test_02_fixture_style.py -s -v # the same with fixtures
uv run pytest tests/lecture_8/before_after --setup-show -q                # S P M C F = scopes
uv run pytest tests/lecture_8/before_after -m smoke -s -v                 # @BeforeGroups
uv run pytest tests/lecture_8/before_after/test_05_playwright.py -s -v    # log in once per class
```

## 02 · Configuration

```powershell
uv run pytest tests/lecture_8 -q                                # header: configfile: pyproject.toml
uv run pytest -c tests/lecture_8/pytest-example.ini             # header: configfile: …pytest-example.ini
uv run pytest tests/lecture_8 --strict-markers -q               # an unknown marker becomes an error
```

## 03 · Plugins

```powershell
uv run pytest tests/lecture_8/test_04_plugins.py -k parallel             # about 4 s
uv run pytest tests/lecture_8/test_04_plugins.py -k parallel -n 4        # about 1 s
uv run pytest tests/lecture_8/test_04_plugins.py -k flaky -v             # RERUN, then PASSED
uv run pytest tests/lecture_8 --reruns 2 --reruns-delay 1 -q
uv run pytest tests/lecture_8 --timeout 60 -q
```

## 04–05 · Allure

```powershell
uv run pytest tests/lecture_8 --alluredir=allure-results --clean-alluredir   # 1. raw results
uv run python allure_tool.py serve                                           # 2. report in the browser
```

One topic at a time (then `serve` again):

```powershell
uv run pytest tests/lecture_8/test_05_allure_steps.py --alluredir=allure-results --clean-alluredir
uv run pytest tests/lecture_8/test_06_allure_metadata.py --alluredir=allure-results --clean-alluredir
uv run pytest tests/lecture_8/test_07_allure_parameters.py --alluredir=allure-results --clean-alluredir
uv run pytest tests/lecture_8/test_08_allure_attachments.py --alluredir=allure-results --clean-alluredir
uv run pytest tests/lecture_8/before_after/test_05_playwright.py --alluredir=allure-results --clean-alluredir
uv run pytest tests/lecture_8 --allure-severities blocker,critical --alluredir=allure-results --clean-alluredir
```

## 06 · History (trends)

```powershell
uv run pytest tests/lecture_8 --alluredir=allure-results --clean-alluredir
uv run python allure_tool.py generate      # allure-report/ + keeps history
uv run pytest tests/lecture_8 --alluredir=allure-results --clean-alluredir
uv run python allure_tool.py generate      # now the report has a trend
uv run python allure_tool.py open
```

## Red demos (fail on purpose)

```powershell
$env:LECTURE8_FAIL = "1"                                                      # switch on
uv run pytest tests/lecture_8/test_01_lifecycle.py -v -rA                      # FAILED, ERROR
uv run pytest tests/lecture_8/before_after/test_03_after_always_runs.py -s -v  # "after" still runs
uv run pytest tests/lecture_8/test_04_plugins.py -k hangs                      # timeout
uv run pytest tests/lecture_8 --alluredir=allure-results --clean-alluredir     # screenshot on failure
uv run python allure_tool.py serve
Remove-Item Env:LECTURE8_FAIL                                                 # switch off
```

## If something goes wrong

| Problem | Fix |
|---|---|
| `uv` is not found | the `$env:Path` line from step 0 |
| `java` is not found | install Java (Temurin JRE), open a new terminal |
| saucedemo is slow | `uv run pytest --lf` runs only the failed tests again |
| old results in the report | add `--clean-alluredir` |
| too many browser windows with `-n` | use `-n 2`, or run only non-browser files |
