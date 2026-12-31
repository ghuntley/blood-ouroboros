import json
from pathlib import Path
def bushscript(s):
 assert s.endswith('\n') and '~BQ' not in s and '\r' not in s
 out=['import "std/str-utils.js"','import "std/array.js"','let q = slice [""] 1 2']
 for line in s[:-1].split('\n'):
  assert not line.endswith('\\')
  out+=['let parts = split "'+line.replace('"','~BQ')+'" "~BQ"','let output = array.join parts q','log output']
 return '\n'.join(out)+'\n'
wrap={'bushscript':bushscript}
rows=[('bushscript','BushScript','bushscript',('let n = 6 * 7\nlog n','42\n'),('let x = 1\nwhile x < 4\n log x\n let x = x + 1\nend','1\n2\n3\n'),'let x = 1 +')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadn/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadn-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
