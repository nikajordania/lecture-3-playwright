# Before / After in pytest — like TestNG, with fixtures

pytest has no `@BeforeMethod` annotations. The same job is done by **fixtures**:
the code before `yield` is "before", the code after `yield` is "after", and `scope` says how often.

```python
@pytest.fixture(scope="class", autouse=True)   # how often · every test gets it
def browser_session():
    ...                                         # @BeforeClass
    yield
    ...                                         # @AfterClass  (runs even if a test failed)
```

## TestNG → pytest

| TestNG | pytest: fixture | pytest: xUnit name | File |
|---|---|---|---|
| `@BeforeSuite` / `@AfterSuite` | `scope="session"` | — | `conftest.py` |
| `@BeforeTest` / `@AfterTest` (a `<test>` in testng.xml) | `scope="package"` (a folder) | — | `conftest.py` |
| — (one file) | `scope="module"` | `setup_module` / `teardown_module` | `test_01`, `test_02` |
| `@BeforeClass` / `@AfterClass` | `scope="class"` + `@classmethod` | `setup_class` / `teardown_class` | `test_01`, `test_02` |
| `@BeforeMethod` / `@AfterMethod` | `scope="function"` (default) | `setup_method` / `teardown_method` | `test_01`, `test_02` |
| `@BeforeGroups` / `@AfterGroups` | marker + `usefixtures` | — | `test_04` |
| `alwaysRun = true` | always: the code after `yield` runs after a failed test too | | `test_03` |
| `ITestResult` in `@AfterMethod` | the report saved by a hook in `conftest.py` | | `test_03` |
| `dependsOnMethods` | none on purpose: every test must work alone | | `test_04` |
| a base class with annotations | `conftest.py` + `autouse=True` | | `conftest.py` |

## The order (run with `-s`)

```
@BeforeSuite → @BeforeTest → module → @BeforeClass → @BeforeMethod → TEST → @AfterMethod
                                                     … the next method …
                                      @AfterClass → module → @AfterTest → @AfterSuite
```

Several fixtures in one test: "after" runs in the **reverse** order (the last made is closed first).

## Files

| File | What it shows |
|---|---|
| `conftest.py` | suite (`session`) and test (`package`) fixtures; a hook that keeps the result of each test |
| `test_01_xunit_style.py` | `setup_module`, `setup_function`, `setup_class`, `setup_method` — the TestNG/JUnit look |
| `test_02_fixture_style.py` | the same with fixtures: module, class, method; a fixture that gives a value |
| `test_03_after_always_runs.py` | after a failure, reverse order, `addfinalizer`, the result in "after", error in "before" |
| `test_04_groups.py` | groups = markers, `@BeforeGroups` = a fixture only the group uses |
| `test_05_playwright.py` | saucedemo: log in once per class (`storage_state`), new context per test, screenshot after |
| `journal.py` | `log()` for the prints |

## Run

```powershell
uv run pytest tests/lecture_8/before_after -s -v                                   # see the whole order
uv run pytest tests/lecture_8/before_after/test_01_xunit_style.py -s -v
uv run pytest tests/lecture_8/before_after/test_02_fixture_style.py -s -v
uv run pytest tests/lecture_8/before_after/test_03_after_always_runs.py -s -v
uv run pytest tests/lecture_8/before_after -m smoke -s -v                           # only the group
uv run pytest tests/lecture_8/before_after/test_05_playwright.py -s -v              # opens a browser
uv run pytest tests/lecture_8/before_after --setup-show                             # pytest draws SETUP / TEARDOWN itself
```

Red demos (a failed test, an error in "before"):

```powershell
$env:LECTURE8_FAIL = "1"; uv run pytest tests/lecture_8/before_after/test_03_after_always_runs.py -s -v
Remove-Item Env:LECTURE8_FAIL
```
