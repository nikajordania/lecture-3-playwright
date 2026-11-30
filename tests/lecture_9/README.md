# Lecture 9 · API tests in Python: the first step

The same booking scenario as in Postman (`lecture-9/postman`, folder `02 Booking CRUD`), written twice:

| Package | Library | Test |
|---|---|---|
| `requests_example` | [requests](https://requests.readthedocs.io/) | `test_booking_requests.py` |
| `httpx_example` | [httpx2](https://pypi.org/project/httpx2/) — the maintained fork of httpx | `test_booking_httpx.py` |

Everything is hardcoded in **one test** on purpose: URLs, data, login, checks. No fixtures, no client class, no Allure steps yet. The test shows the raw idea: send a request, check the status, headers and body. Lecture 10 turns it into clean tests.

The scenario: token → create → read by id (path parameter) → search (query parameters) → PUT without token (403) → PUT → PATCH → DELETE → read again (404).

## Run

```powershell
uv sync                                               # installs requests and httpx2
uv run pytest tests/lecture_9 -v                      # everything
uv run pytest tests/lecture_9/requests_example -v
uv run pytest tests/lecture_9/httpx_example -v
```

No browser opens: `conftest.py` here replaces the root `block_ads(page)` fixture.
The tests need the internet (restful-booker.herokuapp.com). If the server is slow, run again: `uv run pytest --lf`.

## request_anatomy: one topic per file

Short tests, one idea each, all with `requests`. They follow the slides of parts 3, 4 and 6.

| File | Slides | What it shows |
|---|---|---|
| `test_01_restful_api.py` | REST, resources, CRUD | collection vs one resource, CRUD on one booking, same path + different methods, stateless token, a method the API does not have |
| `test_02_path_parameters.py` | path params | read our booking by id; ids that do not exist (`999999999`, `0`, `-1`, `abc`); `/booking/` is the collection; `postman-echo /status/{code}` |
| `test_03_query_parameters.py` | query params | `params=` builds the URL; spaces and Georgian letters encoded; the same key twice; filter by name and by date; empty result = 200 + `[]`; unknown parameter ignored |
| `test_04_body.py` | body | `json=`, `data=` (form), `files=` (form-data), raw text; the server saves our body; optional field; broken JSON → 400; two known bugs as `xfail` |
| `test_05_headers.py` | headers, Content-Type vs Accept, auth | headers requests adds itself, our own `X-` header, names ignore case, response headers, Accept JSON vs XML, 418, Basic auth, token in `Cookie` |
| `test_06_response_checks.py` | what to check | status, headers, body (required keys, types, values, date format), time, every element of a list, the error answer, `response.ok`, `raise_for_status()` |

```powershell
uv run pytest tests/lecture_9/request_anatomy -v
uv run pytest tests/lecture_9/request_anatomy/test_03_query_parameters.py -v
```

Expected: everything passes; 3 tests are `xfailed` on purpose — they expect the correct answer (400, 415) and restful-booker answers 500 or 200. If restful-booker ever fixes the bug, `strict=True` turns them red so we notice.

## requests vs httpx2

| | requests | httpx2 |
|---|---|---|
| import | `import requests` | `import httpx2` |
| one call | `requests.get(url, params=..., headers=..., json=..., timeout=10)` | the same with `httpx2.get(...)` |
| base URL | write the whole URL every time | `httpx2.Client(base_url=...)` |
| default timeout | **none**: always pass `timeout=` | 5 s |
| headers for every request | `requests.Session()` | `Client(headers=...)` |
| async, HTTP/2 | no | yes |

`restful-booker` has some answers that break the usual REST rules (200 on create, 201 on delete, 403 without token). The tests check what it really answers and say so in a comment. The full list is in `lecture-9/postman/README.md`.
