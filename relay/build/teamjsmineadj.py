import json
from pathlib import Path
def arrows(s):
 assert s.endswith('\n')
 body=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22').replace("'",r'\x27').replace('=>',r'=\x3e').replace('<-',r'\x3c-')
 return "con <- '"+body+"'\n"
wrap={'arrows':arrows}
rows=[('arrows','Arrows','arrows',('n <- 6\ncon <- n * 7','42\n'),('x <- "cat"\ncon <- x + "dog"','catdog\n'),'con <- 7 +')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadj/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadj-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
