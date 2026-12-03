# Software testing course: CI experiment

Actual inventory: 51 unit, 22 API, 6 UI tests. Push and pull_request require 73 functional tests and the protected main branch requires test-gate. UI is nightly/manual.

Real failure-to-fix history: [PR #1](https://github.com/shm-c/software-testing-lab9-ci/pull/1). Both original contract failures were fixed without changing assertions. [Report](report.md), [pyramid](pyramid.md), [offline original evidence](run.log), [workflow](.github/workflows/test.yml).

Controlled execution-stage benchmark: 1.085s sequential → 0.554s parallel (three paired measurements, one Runner; excludes dependency installation and CI queue). Full scope and raw values are in the report.

Teaching source: course lab modules/specifications, with added tests and CI scripts. Original course workspace and historical lab results remain unchanged. AI assistance: ChatGPT, 2026-12-03, configuration, execution support and evidence drafting. Public copy excludes student identity and credentials.

Run locally with Python3.12: `python -m pip install -r ci/requirements.lock`, then `python ci/run_suite.py lab1` (also lab3/lab4/lab5). UI additionally needs `ci/requirements-ui.lock` and Playwright Chromium. Use GitHub Actions Run workflow with include_ui=true for cloud UI.
