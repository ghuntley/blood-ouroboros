"""Check nested wrappers with the actual table, no cached outputs."""
from blocks import *
from test import *
def check(full,selected):
    names,initial=construct(full)
    table=initial.decode().split('r#"')[1].split('"#')[0]
    for i,(_,group) in enumerate(order(full)):
        *wrappers,anchor=group.split()
        if selected and anchor not in selected:continue
        source=(R/'build/anchors'/(anchor+'.in')).read_text()
        chain=[]
        for name in reversed(wrappers):
            new=wrap[name](source)
            chain.append((name,new,source))
            source=new
        for n,s,target in reversed(chain):
            if n in ('c','cpp'):continue
            t=time.monotonic()
            try:
                program=s.replace(D,java_table(table,n))
                if n=='uiua':program=rustlangs.uiua_lines(program)
                out=run(n,program.encode())
                seq=group.split()
                expected=target.replace(D,java_table(table,seq[seq.index(n)+1]))
                if n=='rune':expected=rustlangs.uiua_lines(expected)
                expected=expected.encode()
                if out!=expected:
                    j=next((i for i,(x,y) in enumerate(zip(out,expected)) if x!=y),min(len(out),len(expected)))
                    raise ValueError((j,out[j:j+40],expected[j:j+40]))
                print('PASS',n,round(time.monotonic()-t,3),flush=True)
            except Exception as e:
                print('FAIL',n,str(e)[:200],flush=True)
                failures.append(n)
if __name__=='__main__':
    failures=[]
    check(True,sys.argv[1:])
    if failures:sys.exit(1)
