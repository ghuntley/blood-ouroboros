from pathlib import Path
import json
def orynx(s):
 assert s.endswith('\n') and '\\' not in s
 return 'log("'+s[:-1].replace('"','\\"')+'");\n'
wrap={'orynx':orynx}
rows=[('orynx','Orynx','orynx',('a=6;log(*(a,7));','42\n'),('log(+("Hi","!"));','Hi!\n'),'log("bad);')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempk/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempk-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
