"""Compare the upstream and optimized JS BQN compiler on the same Wasmer guest."""
import argparse
from pathlib import Path
import json
import subprocess
import tempfile
import time
import hashlib
from test import R, command
from blocks import D, order, wrap, java_table
from bqn_patch import optimize

host=';let vout=bqn(std.in.readAsString());std.out.puts(typeof vout==="number"?String(vout):unstr(vout))\n'
compiler=r"""
function serialize(x) {
  if (typeof x==="function") return ["function",x.prim,x.m];
  if (Array.isArray(x)) return ["array",x.sh,x.fill instanceof Function?null:serialize(x.fill),x.map(serialize)];
  if (typeof x==="number" && !Number.isFinite(x)) return ["number",String(x)];
  return x;
}
for (const src of JSON.parse(std.in.readAsString())) {
  let answer;
  try {answer=["ok",serialize(compile(src))];}
  catch(error) {answer=["error",error.kind,serialize(error.message)];}
  std.out.puts(JSON.stringify(answer)+"\n");
}
"""

def invoke(root, script, data):
    cmd=command("bqn")
    cmd[cmd.index("--volume")+1]=str(root)+":/tools"
    cmd[-1]="/tools/"+script
    proc=subprocess.run(cmd,input=data,capture_output=True,timeout=300)
    if proc.returncode:
        raise RuntimeError(proc.returncode,proc.stderr[:180])
    return proc.stdout

def sources(bqn):
    yield from ['6×7','+´1‿2‿3','"abc""xyz"','"a\nb"',"'#'",'@','"a🐍b"', '𝕩','"','', ' #\n','1 # "test"\n+4', '"a"∾"b"']
    for fn in sorted((bqn/"test/cases").glob("*.bqn")):
        for line in fn.read_text().splitlines():
            if line.strip() and not line.lstrip().startswith("#"):
                yield line.split(" % ",1)[-1]

def check(root, bqn):
    inputs=list(sources(bqn))
    outputs=[]
    for v in ('base','fast'):
        script=(root/(v+'.js')).read_text()
        (root/'compiler.js').write_text(script.removesuffix(host)+compiler)
        data=invoke(root,'compiler.js',json.dumps(inputs).encode())
        outputs.append(data.split(b'\n')[:-1])
    if not all(len(x)==len(inputs) for x in outputs):
        raise ValueError("compiler output count mismatch")
    differing=[s for s,a,b in zip(inputs,*outputs) if a!=b]
    if differing:
        raise ValueError(len(differing),differing[:4])
    ok=sum(x.startswith(b'["ok",') for x in outputs[0])
    print("PASS",len(inputs),"compiler comparisons,",ok,"accepted and",len(inputs)-ok,"rejected",flush=True)

def bench(root, size):
    seq=next(g.split() for _,g in order(True) if "bqn" in g.split())
    target=(R/'build/anchors'/(seq[-1]+'.in')).read_text()
    for n in reversed(seq[seq.index("bqn")+1:-1]):
        target=wrap[n](target)
    seed=(R/'seed.blood').read_text().split('r#"')[1].split('"#')[0]
    data=(seed*(size//len(seed)+1))[:size]
    source=wrap["bqn"](target).replace(D,data).encode()
    expected=target.replace(D,java_table(data,seq[seq.index("bqn")+1])).encode()
    for v in ("base","fast"):
        start=time.monotonic()
        actual=invoke(root,v+".js",source)
        elapsed=time.monotonic()-start
        if actual!=expected:
            raise ValueError("incorrect wrapper",v)
        print("PASS",v,len(source),"source bytes",round(elapsed,3),"seconds",hashlib.sha256(actual).hexdigest(),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bqn",type=Path,help="BQN source tree containing docs/bqn.js and test/cases")
    p.add_argument("--size",type=int,default=65536)
    args=p.parse_args()
    original=(args.bqn/"docs/bqn.js").read_bytes()+host.encode()
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        (root/'base.js').write_bytes(original)
        (root/'fast.js').write_bytes(optimize(original))
        check(root,args.bqn)
        bench(root,args.size)
