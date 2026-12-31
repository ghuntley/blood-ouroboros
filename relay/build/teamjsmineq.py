from pathlib import Path
import json
def fjs(s):
 assert s.endswith('\n')
 return '. '+json.dumps(s[:-1],ensure_ascii=False).replace('*/',r'*\/')+'\n'
wrap={'fjs':fjs}
rows=[('fjs','fjs','fjs',('. * 6 7\n','42\n'),('x= 3\n. + x 2\n','5\n'),'. missingWord\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineq/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineq-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
