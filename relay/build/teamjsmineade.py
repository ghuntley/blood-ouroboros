import json
from pathlib import Path
import rustqts
import teamrustp
class Source(str):pass
def arepa(s):
 assert not set(s)&set('()+-*/"')
 x=Source('(if 1 "'+s+'" "")\n')
 x.simply=s
 return x
def qgo(x):
 if not hasattr(x,'simply'):return rustqts.qgo(x)
 return 'print(`(if 1 `,string(34));'+rustqts.qgo(x.simply)+';print(string(34),` `,string(34),string(34),`)\n`)'
teamrustp.encoders['arepa']=rustqts.emit
wrap={'arepa':arepa,'qgo':qgo}
rows=[('arepa','Arepa','arepa',('(* 2 (+ 4 1))','10'),('(if 0 "yes" "no")','no'),'(/ 5 0)')]
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineade/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineade-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
