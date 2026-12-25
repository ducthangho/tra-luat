#!/usr/bin/env python3
"""ten-ca.py <scripts/>: in tên mọi ca của test_dkmt.py, không chạy ca nào."""
import concurrent.futures as cf, runpy, sys


class Names(cf.ThreadPoolExecutor):
    def map(self, fn, items):
        print(*sorted(name for name, _ in items), sep="\n", file=sys.stderr)
        return iter(())


cf.ThreadPoolExecutor = Names
script = sys.argv[1] + "/test_dkmt.py"
sys.argv = [script]
runpy.run_path(script, run_name="__main__")
