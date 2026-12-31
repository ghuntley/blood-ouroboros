from pathlib import Path
import json
def isle(s):
 assert s.endswith('\n')
 return '("'+s[:-1].replace('\\','\\\\').replace('"','\\"')+'");\n'
wrap={'isle':isle}
rows=[('isle','Isle','isle',('x = 6; x * 7;', '42\n'),('if (1 < 2) { "true"; } else { "false"; };','true\n'),'1 + ;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineb/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineb-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
