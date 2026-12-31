"""Validate each Rust source from generated group templates using the native compiler."""
from pathlib import Path
from slotcodec import decode
from blocks import construct,order
from test import run,G,sha
import subprocess as sp,tempfile
def native_rust(source):
 with tempfile.TemporaryDirectory() as td:
  p=Path(td)/'main.rs';p.write_bytes(source)
  sp.run(['rustc','--edition=2021','-o','main','main.rs'],check=True,timeout=45,cwd=td)
  return sp.run([str(Path(td)/'main')],input=b'',capture_output=True,check=True,timeout=15,cwd=td).stdout
if __name__=='__main__':
 for src,want in G['rust']['tests']:
  assert native_rust(src.encode())==want.encode()==run('rust',src.encode())
 for full in (False,True):
  names,seed=construct(full)
  d=seed.decode().split('r#"')[1].split('"#')[0];slots=d.split('X')
  i=next(i for i,(_,group) in enumerate(order(full)) if 'rust' in group.split())
  source=decode(i,slots[2*i])+d.encode()+decode(i,slots[2*i+1])
  for n in order(full)[i][1].split():
   if n=='rust':break
   source=run(n,source)
  out=native_rust(source)
  assert out==run('rust',source)
  print('PASS rustc',full,len(source),sha(source),len(out),sha(out),flush=True)
