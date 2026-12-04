# Static analysis: after

Commit: 04fad6b18fb3e0a357b3918cddf7f45ee57b6553

## Black

Command: `black --check --diff src tests`

Exit code: 0

~~~~text
All done! ✨ 🍰 ✨
16 files would be left unchanged.

~~~~

## Flake8

Command: `flake8 src --extend-ignore=CCR001`

Exit code: 0

~~~~text

~~~~

## Cognitive complexity

Command: `flake8 src --select=CCR001 --max-cognitive-complexity=7`

Exit code: 0

~~~~text

~~~~

## Pyrefly

Command: `pyrefly check --config pyrefly.toml`

Exit code: 0

~~~~text
 INFO Checking project configured at `/home/runner/work/static-analysis-hw6/static-analysis-hw6/pyrefly.toml`
 INFO 0 errors

~~~~

## Vulture

Command: `vulture src vulture_whitelist.py`

Exit code: 0

~~~~text

~~~~

## Bandit

Command: `bandit -r src`

Exit code: 0

~~~~text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.16
[manager]	WARNING	Test in comment: only is not a test name or id, ignoring
[manager]	WARNING	Test in comment: dumps is not a test name or id, ignoring
[manager]	WARNING	Test in comment: never is not a test name or id, ignoring
[manager]	WARNING	Test in comment: loads is not a test name or id, ignoring
[manager]	WARNING	Test in comment: fixed is not a test name or id, ignoring
[manager]	WARNING	Test in comment: executable is not a test name or id, ignoring
[manager]	WARNING	Test in comment: validated is not a test name or id, ignoring
[manager]	WARNING	Test in comment: argument is not a test name or id, ignoring
[manager]	WARNING	Test in comment: no is not a test name or id, ignoring
[manager]	WARNING	Test in comment: shell is not a test name or id, ignoring
[manager]	WARNING	Test in comment: no is not a test name or id, ignoring
[manager]	WARNING	Test in comment: shell is not a test name or id, ignoring
[manager]	WARNING	Test in comment: host is not a test name or id, ignoring
[manager]	WARNING	Test in comment: validated is not a test name or id, ignoring
Run started:2026-12-04 12:37:56.913873+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 548
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 3

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):

~~~~

## Pytest

Command: `/opt/hostedtoolcache/Python/3.12.16/x64/bin/python -m pytest`

Exit code: 0

~~~~text
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-8.1.1, pluggy-1.7.0
rootdir: /home/runner/work/static-analysis-hw6/static-analysis-hw6
configfile: pytest.ini
testpaths: tests
plugins: platformdirs-4.14.9
collected 71 items

tests/ru/hse/client/TestServerClientSystem.py ..                         [  2%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py ..............   [ 22%]
tests/ru/hse/client/TestServerlessAccountModuleData.py ................. [ 46%]
                                                                         [ 46%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py ............  [ 63%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py ............. [ 81%]
.............                                                            [100%]

============================== 71 passed in 8.89s ==============================

~~~~

