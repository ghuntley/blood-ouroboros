import json
from pathlib import Path
def ait(s):
 assert s.endswith('\n') and not any(x in s for x in ('"', "'", '\\'))
 return "'"+s[:-1]+"' .\n"
wrap={'ait':ait}
rows=[('ait','Ait','ait-lang',('3 4 + .','7\n'),('7 dup * .','49\n'),'unknownWord')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadr/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadr-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
