from pathlib import Path
import json
def mesgjs(s):
 assert s.endswith('\n')
 q=min(('"',"'"),key=s.count)
 body=json.dumps(s[:-1],ensure_ascii=False)[1:-1]
 if q=="'":
  body=body.replace('\\"','"').replace("'","\\'")
 return '@c(log '+q+body+q+')\n'
wrap={'mesgjs':mesgjs}
rows=[('mesgjs','Mesgjs','mesgjs',('@c(log 6(* 7))','42\n'),('#(nset x=7) @c(log #x(+ 2))','9\n'),'@c(log')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempn/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempn-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
