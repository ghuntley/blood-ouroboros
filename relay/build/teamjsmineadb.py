import json
from pathlib import Path
def demi(s):
 assert s.endswith(chr(10)) and chr(96) not in s and chr(92) not in s and chr(36)+"{" not in s
 return "print("+chr(96)+s[:-1]+chr(96)+")"+chr(10)
wrap={'demi':demi}
rows=[('demi','Demi','demi',('fn sq(x){ return x*x; } print(sq(6))','36\n'),('let a=6; print(a*7)','42\n'),'print(;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadb/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadb-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
