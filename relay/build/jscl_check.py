"""Check JSCL against its unmodified host and run Coco -> Sym -> Common Lisp."""
import argparse
import hashlib
import subprocess
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from blocks import D, order, wrap, construct
from test import R, command
from jscl_patch import optimize

def invoke(guest, data, original=False):
    cmd=command(guest)
    if original:
        cmd[cmd.index('--volume')+1]=str(R/'build/jscl')+':/tools'
        cmd[-1]='/tools/original.js'
    return subprocess.run(cmd,input=data,capture_output=True,timeout=120)

def compare(src):
    p=invoke('commonlisp',src.encode(),True)
    q=invoke('commonlisp',src.encode())
    if p.returncode or (p.returncode,p.stdout)!=(q.returncode,q.stdout):
        raise ValueError(src,p.returncode,p.stdout[:60],q.returncode,q.stdout[:60])
    return True

def tests():
    yield '(* 6 7)'
    yield '(reverse "abc")'
    yield '""'
    yield r'"a\\b\"c"'
    yield '"line 1\nline 2"'
    yield '(let ((name "🐍αß")) (length name))'
    yield '(concatenate (quote string) "α" "" "β" "🐍")'
    yield '(concatenate (quote string))'
    yield '(concatenate (quote string) (list #\\X #\\Y) "test")'
    yield '(length (concatenate (quote vector) #(1 2) #(3 4)))'
    yield '(let ((s (concatenate (quote string) "ab" "c"))) (fill-pointer s))'
    yield '(let ((s (concatenate (quote string) "ab" "cd"))) (setf (fill-pointer s) 2) (concatenate (quote string) s "x"))'
    yield '(let ((s (concatenate (quote string) "ab" "cd"))) (setf (char s 1) #\\X) s)'
    yield '(let ((s "cat")) (if (string= s "cat") "yes" "no"))'
    yield '(read-from-string "\\"ab\\"")'
    yield '(reverse (concatenate (quote string) "abc" "def"))'
    yield '(concatenate (quote string) "a" (reverse "bc") "d")'
    yield '(length (concatenate (quote string) "a" "b" "c"))'
    yield '(concatenate (quote string) "'+"abc'd"+'" "x\\"y")'
    yield '(subseq "abcdef" 2 5)'
def bench(size):
    # Construct from this exact build. Only the rapyd pair is decoded by Coco.
    table=construct(True)[1].decode().split('r#"')[1].split('"#')[0]
    if size:
        parts=table.split('X')
        overhead=len(parts)-1+len(parts[28])+len(parts[29])
        if size<overhead:
            raise ValueError('size below the encoded anchor length')
        payload=''.join(parts)
        needed=size-overhead
        parts=[s if i in (28,29) else '' for i,s in enumerate(parts)]
        parts[0]=(payload*(needed//len(payload)+1))[:needed]
        table='X'.join(parts)
    prefix,chain=next((p,g.split()) for p,g in order(True) if 'commonlisp' in p.split())
    anchor=R/'build/anchors'
    expected=(anchor/(chain[-1]+'.in')).read_text()
    for n in reversed(chain[:-1]):
        expected=wrap[n](expected)
    expected=expected.replace(D,table).encode()
    data=(anchor/'coco.in').read_text().replace(D,table).encode()
    for guest in ['coco',*prefix.split()]:
        before=time.monotonic()
        p=invoke(guest,data)
        elapsed=time.monotonic()-before
        if p.returncode:
            raise RuntimeError(guest,p.returncode,p.stderr[:160])
        print(guest,len(data),'source bytes',round(elapsed,3),'seconds',flush=True)
        data=p.stdout
    if data!=expected:
        raise ValueError('Next source differs from expected output')
    print('PASS',len(data),'bytes',hashlib.sha256(data).hexdigest(),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size',type=int,default=0)
    parser.add_argument('--compare',action='store_true')
    args=parser.parse_args()
    if args.compare:
        orig=(R/'build/jscl/original.js').read_bytes()
        if (R/'tools/commonlisp.js').read_bytes()!=optimize(orig):
            raise ValueError('Patched JSCL differs from build output')
        with ThreadPoolExecutor(3) as pool:
            result=list(pool.map(compare,tests()))
        print('PASS',len(result),'original vs optimized status and stdout comparisons',flush=True)
    bench(args.size)
