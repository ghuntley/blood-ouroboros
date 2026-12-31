"""Differential tests against the original Endoh BLC8 interpreter on macOS."""
from pathlib import Path
from blc import program
import subprocess as sp,hashlib,sys
root=Path(__file__).resolve().parent.parent
def check(label,src,want=None):
 outputs=[]
 for command in (['/usr/bin/ruby','--disable-gems',str(root/'tools/blc.rb')],['wasmer','run','--offline',str(root/'guests/blc8.wasm')]):
  outputs.append(sp.run(command,input=src,capture_output=True,check=True,timeout=90).stdout)
 assert outputs[0]==outputs[1] and (want is None or outputs[0]==want)
 print('PASS',label,len(src),len(outputs[0]),hashlib.sha256(outputs[0]).hexdigest(),flush=True)
def pack(bits):
 return int(bits+'0'*(-len(bits)%8),2).to_bytes((len(bits)+7)//8,'big')
i='0010'
nil='000010'
for s in (b'',b'Hi',b'OK',bytes(range(256)),b'\0\xff\n\0'):
 check('identity',pack(i)+s,s)
 check('constant',program(s),s)
 check('composition',pack('00'+'01'+i+'10')+s,s)
 check('self-app-id',pack('01'+i+i)+s,s)
 check('ignore-input',pack('00'+nil)+s,b'')
 # A diverging argument discarded by a constant function.
 w='00'+'01'+'10'+'10'
 check('lazy',pack('01'+'00'+i+'01'+w+w)+s,s)
for filename in sys.argv[1:]:
 check('external',Path(filename).read_bytes())
