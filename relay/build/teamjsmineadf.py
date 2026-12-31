import json
from pathlib import Path
import teamjsmineadd
def denner(s):
 assert s.endswith('\n') and '"' not in s
 return 'log.print("'+s[:-1].replace('{','{" + "')+'")\n'
def crudx(s):
 return teamjsmineadd.crudx(s).replace(r'\"',"'+String.fromCharCode(34)+'")
wrap={'denner':denner,'crudx':crudx}
rows=[('denner','Denner','denner',('log.print(6*7)','42\n'),('log.print("Result {2*5}")','Result 10\n'),'log.print(1 2)')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadf/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadf-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
