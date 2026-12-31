from pathlib import Path
import json
def orienteddirect(s):
 assert s.endswith('\n')
 q=min(('"',"'"),key=s.count)
 body=json.dumps(s[:-1],ensure_ascii=False)[1:-1]
 if q=="'":
  body=body.replace('\\"','"').replace("'","\\'")
 return '@log('+q+body+q+');\n'
wrap={'orienteddirect':orienteddirect}
rows=[('orienteddirect','Oriented-Direct','orienteddirect',('val n = 6; @log(n * 7);','42\n'),('fn sub(a,b){ return a - b; } @log(sub(10,3));','7\n'),'val = ;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempl/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempl-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
