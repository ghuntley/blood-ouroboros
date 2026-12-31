from pathlib import Path
import json
def hindimejs(s):
 assert s.endswith('\n') and '"' not in s and '#' not in s
 return ''.join('BOLO "'+l+'"\n' for l in s[:-1].split('\n'))
def rang(s):
 from teamjsmineqth import rang as base
 return base(s).replace('#',r'\x23')
wrap={'hindimejs':hindimejs}
rows=[('hindimejs','HindimeJS','hindimejs',('x HAI 6\nBOLO x * 7\n','42\n'),('name HAI "Mina"\nBOLO "Namaste " + name\n','Namaste Mina\n'),'BOLO "broken\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminei/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminei-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
