"""Independent example tests in isolated Wasmer processes. Full laps stay serial."""
from concurrent.futures import ThreadPoolExecutor
from test import G,test
import sys
with ThreadPoolExecutor(max_workers=20) as pool:
    list(pool.map(lambda n:test([n]),sys.argv[1:] or G))
