"""Differential Whitespace test. Requires Wasmer and native Ruby on the build side."""
from pathlib import Path
import hashlib, subprocess, time, sys, tempfile
R=Path(__file__).resolve().parents[1]
def ws(d):return d.translate(str.maketrans('012',' \t\n')).encode()
def num(x):return ('1' if x<0 else '0')+format(abs(x),'b')+'2'
def push(x):return '00'+num(x)
def examples():
    show='1201'
    emit='1200'
    yield 'character',push(65)+emit,b'A'
    yield 'duplicate',push(3)+'0201000'+show,b'6'
    yield 'mul',push(6)+push(7)+'1002'+show,b'42'
    yield 'div',push(-7)+push(3)+'1010'+show,b'-3'
    yield 'mod',push(7)+push(-3)+'1011'+show,b'-2'
    yield 'stack',push(6)+push(8)+'010'+num(1)+show+'021'+show+'022',b'66'
    yield 'slide',push(6)+push(7)+push(8)+'012'+num(1)+show+show,b'86'
    yield 'heap',push(-1)+push(104)+'110'+push(-1)+'111'+emit,b'h'
    yield 'loop',push(4)+'20002'+'020'+show+push(1)+'1001'+'02021012'+'20202'+'20012'+'022',b'4321'
    yield 'branch',push(-1)+'21102'+push(88)+emit+'20002'+push(89)+emit,b'Y'
    yield 'call','20102'+'20102'+'222'+'20002'+push(97)+emit+'212',b'aa'
def timed(cmd,data):
    start=time.monotonic()
    p=subprocess.run(cmd,input=data,capture_output=True,check=True,timeout=300)
    return p.stdout,time.monotonic()-start
fast=['wasmer','run','--offline',str(R/'guests/wsfast.wasm')]
ref=['ruby',str(R/'tools/whitespace.rb')]
old=['wasmer','run','--offline','--volume',str(R/'tools')+':/tools',str(R/'guests/ruby.wasm'),'--','--disable-gems','/tools/whitespace.rb']
def compare(name,data,want=None):
    a,t=timed(fast,data)
    b,u=timed(ref,data)
    c,v=timed(old,data)
    if a!=b or b!=c or (want is not None and a!=want):raise ValueError((name,a[:30],b[:30],c[:30],want))
    print('PASS',name,len(data),len(a),hashlib.sha256(a).hexdigest(),f'C-WASI {t:.4f} native-Ruby {u:.4f} WASI-Ruby {v:.4f}',flush=True)
if __name__=='__main__':
    for name,d,want in examples(): compare(name,b'comments'+ws(d+'222'),want)
    for d in ['0','2222','20202222',push(9)+push(0)+'1010222',push(1<<63)+'222','212222','022222']:
        p=subprocess.run(fast,input=ws(d),capture_output=True,timeout=3)
        if p.returncode!=1:raise ValueError(('invalid',d,p.returncode))
    print('PASS rejected 7 malformed or invalid programs')
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'test.ws'
        path.write_bytes(ws(push(2)+'1210'+push(2)+'1111200'+push(3)+'1211'+push(3)+'1111201222'))
        got,_=timed(fast[:-1]+['--volume',td+':/program',fast[-1],'--','/program/test.ws'],b'Z-21\n')
        if got!=b'Z-21':raise ValueError(got)
        print('PASS character and number input')
    if sys.argv[1:]:
        data=Path(sys.argv[1]).read_bytes()
    else:
        from blocks import construct,D
        from test import run
        _,seed=construct(True)
        print('seed',len(seed),hashlib.sha256(seed).hexdigest())
        table=seed.decode().split('r#"')[1].split('"#')[0]
        data=run('ruby',(R/'build/anchors/ruby.in').read_text().replace(D,table).encode())
    print('Whitespace input',hashlib.sha256(data).hexdigest())
    compare('relay',data)
