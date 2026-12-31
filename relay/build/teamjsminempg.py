from pathlib import Path
import json
def ownscript(s):
 assert s.endswith('\n')
 # The compiler emits decoded literal contents directly into JS double quotes.
 inner=json.dumps(s[:-1],ensure_ascii=False)[1:-1]
 return 'fn main() -> string { return '+json.dumps(inner,ensure_ascii=False)+' }\n'
wrap={'ownscript':ownscript}
rows=[('ownscript','OwnScript','ownscript',('fn main() -> number { return 6*7 }','42\n'),('fn add(a: number, b: number) -> number {return a+b} fn main() -> number {return add(2,7)}','9\n'),'fn main() -> string { return 6 }')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempg/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempg-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
