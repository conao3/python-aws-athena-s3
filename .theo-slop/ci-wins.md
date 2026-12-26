# CI execution time

One candidate for .github/workflows/ci.yml, job check. Cache the pip download directory for the layer, keyed by runner OS, architecture, Python version and layer lock hash. Keep the clean install and directory check. The layer clean target removes local build outputs and .venv.

| Cold install (s) | Warm install (s) | Saved (s) |
|---:|---:|---:|
| 14.131433317 | 7.425129190 | 6.706304127 |
| 9.761861839 | 5.752050319 | 4.009811520 |

Codex Cloud, CPython 3.14.10, pip 26.3.1. Each pair uses an initially empty cache shared within the pair and fresh target directories. Time each subprocess with perf_counter_ns. Supply all ten name==version pins from app/function-layer/m1/poetry.lock to
`python -m pip install --disable-pip-version-check -q --cache-dir CACHE --target TARGET PINS...`.
These local savings exclude queue time, Poetry export, cache transfer and other job steps. Verify net savings on GitHub before adoption.

The single job runs nix develop --command make check. No explicit persistent Nix store or Poetry cache, PR concurrency cancellation or job timeout. Cancellation only helps superseded runs. Timeouts bound stalls. No Cargo, forced serial builds, explicit tool compilation or duplicate job. Root install and layer packaging exercise separate environments. Both uses entries are release tags. No workflow edits.

WORKFLOW_ACTIONS_LOCK_NEEDED: no
