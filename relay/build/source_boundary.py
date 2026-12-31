"""Locate observed source-size boundaries without assuming literal limits."""
from test import R,command,sha
from blocks import order,wrap,D,java_table
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor

def samples():
    for _,g in order(True):
        *wr,anchor=g.split()
        s=(R/'build/anchors'/(anchor+'.in')).read_text()
        successor=anchor
        for n in wr[::-1]:
            old=s
            s=wrap[n](s)
            if n in ('rego','velin','morrow'):
                for length in (4194303,4194304,4194305):
                    size=length-len(s.replace(D,'').encode())
                    d=(('0123456789abcdef'*256+'X')*(size//4097+1))[:size]
                    program=s.replace(D,d).encode()
                    assert len(program)==length
                    yield n,program,old.replace(D,java_table(d,successor)).encode()
            successor=n

def check(item):
    n,s,want=item
    p=sp.run(command(n),input=s,capture_output=True,timeout=90)
    if p.returncode==0 and p.stdout==want:
        return f'{n} {len(s)} MATCH {sha(p.stdout)}'
    message={'rego':'exceeds maximum allowed policy file size 4194304 bytes','velin':'source exceeds 4 MiB','morrow':'exceeds max source size'}[n]
    if p.returncode!=0 and not p.stdout and message.encode() in p.stderr:
        return f'{n} {len(s)} REJECT {message}'
    raise RuntimeError((n,len(s),p.returncode,p.stderr[:300]))
with ThreadPoolExecutor(3) as pool:
    for row in pool.map(check,samples()): print(row,flush=True)
