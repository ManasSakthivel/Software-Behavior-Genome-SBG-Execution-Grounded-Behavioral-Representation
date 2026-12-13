# Known issues

## KI-1: tests/test_tracer_isolation.py aborts (rc 134) on the Mac system Python 3.9.6
- Interpreter that aborts: `/usr/bin/python3`, `Python 3.9.6 (default, May 22 2026, 11:13:45) [Clang 21.0.0 (clang-2100.1.1.101)]` (Apple Command Line Tools).
- Command: `/usr/bin/python3 -m pytest tests/test_tracer_isolation.py -q -p no:cacheprovider` -> process exit code 134 (SIGABRT, no pytest summary). The single test `-k test_recursion_error_triggers_early_abort` also exits 134, so the abort is in that test (a deliberate deep-recursion test).
- Identical with all readiness changes stashed (full `tests/` run, same abort at the same test), so it predates the readiness branch.
- CORRECTION: the Phase 0 update said this was CPython 3.13.5. That was wrong. The plain `python3` on the login PATH is the Apple 3.9.6 build. The pyenv 3.13.5 (`3.13.5 (main, Jul 28 2026, 11:59:44) [Clang 17.0.0 (clang-1700.0.13.5)]`) has no pytest installed (stdlib-only environment), so the test was NOT run on 3.13.5 natively.
- Container: the same file passes in the arm64 container (`sbg-repro:local`, CPython 3.13.18 [GCC 14.2.0]): 15 passed in 19.94 s. The earlier s390x container run passed the full suite (803 passed, 4 skipped).
- No test or sbg/ file was modified. Cause not investigated beyond this; the scope of the issue is a native macOS 3.9 interpreter that this repo does not target (requirements target CPython 3.13.x).
