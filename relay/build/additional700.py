"""Supplementary string tests for nine CPython-hosted guests, and a known discrepancy."""
from test import run
programs={'arcyou':'"relay"','flax':'"relay"','commata':'"relay"','ly':'"relay"&o','pushy':'`relay`"','jellyfish':'P"relay"','haystack':'"relay"O|','minko':'"relay"$O.','asciidots':'.-$"relay"'}
for n,s in programs.items():
 data=run(n,s.encode())
 expected=b'relay' if n in ['ly','minko'] else b'relay\n'
 assert data==expected,(n,data)
 print(n,repr(s),repr(data))
print('Minkolang upstream loop discrepancy, expected Hi, observed',repr(run('minko',b'"Hi"(O).')))
