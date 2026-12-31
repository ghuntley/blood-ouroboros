"""Bound the depth of Kern's binary expression tree without changing its runtime."""
import json
import re
labels={}
def register(reg):pass

def kern(s):
    assert s.endswith('\n')
    text=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace("'",r"\'")
    fields=re.split(r'(\\"| )',text)
    parts=["'"+item+"'" if index%2==0 else ('chr(32)' if item==' ' else 'chr(34)') for index,item in enumerate(fields)]
    while len(parts)>48:
        parts=['('+'+'.join(parts[i:i+48])+')' for i in range(0,len(parts),48)]
    return 'output('+'+'.join(parts)+')\n'
wrap={'kernproto':kern}
