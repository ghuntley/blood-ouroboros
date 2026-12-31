"""Compare Jzero handoffs with a JDK installed in the build environment.
Run only on trusted, reviewed relay programs. No JDK is used during replay.
"""
from pathlib import Path
import subprocess as sp,tempfile

def native_java(source,release8=False):
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'Relay.java'
        p.write_bytes(source)
        flags=['--release','8'] if release8 else []
        sp.run(['javac',*flags,'-encoding','UTF-8','-proc:none','Relay.java'],cwd=td,check=True,capture_output=True,timeout=45)
        return sp.run(['java','-Dfile.encoding=UTF-8','-cp','.','Relay'],cwd=td,input=b'',capture_output=True,check=True,timeout=30).stdout

if __name__=='__main__':
    from test import run,G,sha
    from blocks import construct
    print(sp.check_output(['javac','-version'],text=True).strip(),flush=True)
    for src,want in G['java']['tests']:
        source=src.encode()
        assert native_java(source)==want.encode()==run('java',source)
        print('PASS example',len(source),sha(source),flush=True)
    for full in (False,True):
        names,seed=construct(full)
        source=seed
        for n in names[:names.index('java')]:
            source=run(n,source)
        out=native_java(source)
        assert out==run('java',source)
        print('PASS javac',full,len(seed),sha(seed),len(source),sha(source),len(out),sha(out),flush=True)
