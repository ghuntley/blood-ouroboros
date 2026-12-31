"""Exercise the actual guest programs in independent reduced quine loops."""
from slotcodec import decode,encode,unpack,COMPRESSED,DEFLATE,WIDE
import inspect
from concurrent.futures import ThreadPoolExecutor
from blocks import construct,order
from test import run,sha
def mini(full=True):
    names,initial=construct(full)
    groups=order(full)
    table=initial.decode().split('r#"')[1].split('"#')[0].split('X')
    covered=set()
    jobs=[]
    def verify(slot,entries,steps):
        jobs.append((slot,entries,steps))
    def execute(job):
        slot,entries,steps=job
        slots=['00']*len(table)
        for i,pair in entries.items():slots[2*i:2*i+2]=pair
        d='X'.join(slots).encode()
        def seed(i):
            return decode(i,slots[i*2])+d+decode(i,slots[i*2+1])
        start=data=seed(slot)
        for n in steps:
            try:
                data=run(n,data)
            except Exception as exc:
                raise RuntimeError((slot,n,len(data))) from exc
        if data!=start:raise ValueError((slot,steps,sha(data),sha(start)))
        return slot,len(start),sha(start),steps
    # The initial Blood program knows the Lua wrapper. Direct BLC to the
    # unwrapped final JS anchor, which emits Brainfuck restoring Blood.
    from pathlib import Path
    js=(Path(__file__).parent/'anchors/js.in').read_text().split('__INSERT_TABLE__')
    # The direct Lua/BLC-to-JS test bypasses Java. Consume the exact
    # serialized Lua separators, validating all nonfinal chunk lengths.
    from blocks import java_table
    sep=java_table('a'*16001,groups[2][1].split()[0])[16000:-1]
    assert sep and set(sep)<=set('0123456789abcdefx'+chr(92))
    direct=("const chunks=String.raw`__INSERT_TABLE__`.split(String.raw`"+sep+"`);"
            "if (chunks.some((c,i)=>i+1===chunks.length ? !c.length || c.length>16000 : c.length!==16000)) throw Error('invalid separator');"
            "const d=chunks.join('');"+js[1].split(';',1)[1]).split('__INSERT_TABLE__')
    verify(0,{0:table[:2],2:[encode(2,p.encode()) for p in direct]},
           ['blood']+groups[1][1].split()+groups[2][0].split()+['js','grass','brainfuck'])
    for i in range(2,len(groups)-1):
        # Shorten each group by aiming its decoder at a fresh Python return
        # program embedded in the table. Python executes under Wasmer too.
        code=f"';a=d.split('X');import sys;sys.stdout.buffer.write(bytes.fromhex(a[{2*i}])+d.encode()+bytes.fromhex(a[{2*i+1}]))"
        if i in COMPRESSED:
            code="';a=d.split('X');import sys\n"+inspect.getsource(unpack).replace("longcopy=False","longcopy="+str(i in WIDE))+f"sys.stdout.buffer.write(unpack(bytes.fromhex(a[{2*i}]))+d.encode()+unpack(bytes.fromhex(a[{2*i+1}])))"
        if i in DEFLATE:
            code=f"';a=d.split('X');import sys,zlib;h=lambda t:zlib.decompress(bytes.fromhex(t));sys.stdout.buffer.write(h(a[{2*i}])+d.encode()+h(a[{2*i+1}]))"
        verify(i,{i:table[i*2:i*2+2],i+1:[encode(i+1,b"d='"),encode(i+1,code.encode())]},
               groups[i][1].split()+groups[i+1][0].split()+['python'])
    # Loop zero exercises the JS -> Grass -> Brainfuck path against Blood.
    # For the final wrapper group re-encode a shorter JS anchor that closes
    # directly on this group's own source, avoiding unary Grass expansion.
    from blocks import wrap,D
    j=len(groups)-1
    steps=groups[j][1].split()
    assert steps[-1]=='js'
    src=D.join(js).split('let depth=')[0]+'std.out.puts(decodeURIComponent(escape(blood)));\n'
    for n in reversed(steps[:-1]):src=wrap[n](src)
    verify(0,{0:[encode(0,s.encode()) for s in src.split(D)]},steps)
    # Only separate loops overlap. Replay each chain in order and report deterministically.
    with ThreadPoolExecutor(max_workers=4) as pool:
        # Start the long JavaScript-return group first. Keep serialization deterministic.
        order_by_duration = [len(jobs)-1, 0] + list(range(1,len(jobs)-1))
        pending={i:pool.submit(execute,jobs[i]) for i in order_by_duration}
        def report_failure(future):
            if future.exception() is not None:
                import traceback
                traceback.print_exception(future.exception())
        for task in pending.values():
            task.add_done_callback(report_failure)
        for idx in range(len(jobs)):
            slot,size,digest,steps=pending[idx].result()
            print('PASS',slot,size,digest,' -> '.join(steps),flush=True)
            covered.update(steps)
    if covered!=set(names):raise ValueError(set(names)^covered)
    print('COVERAGE',len(covered))
if __name__=='__main__':mini()
