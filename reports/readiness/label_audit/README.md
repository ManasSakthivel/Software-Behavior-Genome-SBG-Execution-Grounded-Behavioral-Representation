# Label-audit data
`blind_cases/` holds the 60 label-free cases given to the auditor. The base programs are stored with a `.txt` suffix (`case_NN_base.py.txt`) so they are treated as data, not first-party source: they use syntax newer than the Python 3.9 and 3.11 CI interpreters. Rename to `.py` to run them under CPython 3.13.
