from pathlib import Path
import json
def pearscript(s):
 assert s.endswith('\n')
 q=min(('"',"'"),key=s.count)
 body=json.dumps(s[:-1],ensure_ascii=False)[1:-1]
 if q=="'":
  body=body.replace('\\"','"').replace("'","\\'")
 return 'log.'+q+body+q+'\n'
wrap={'pearscript':pearscript}
rows=[('pearscript','PearScript','pearscript',('if 1 = 2 {log.1} else {log.9}','9\n'),('log.{j.parse "42"}','42\n'),'log.{')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempm/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempm-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
