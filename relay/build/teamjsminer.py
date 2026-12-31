from pathlib import Path
import json
def stax(s):
 assert s.endswith('\n') and '\0' not in s
 return '"'+s[:-1].replace(chr(96),chr(96)*2).replace('"',chr(96)+'"')+'"P\n'
wrap={'stax':stax}
rows=[('stax','Stax','stax',('6 7*P\n','42\n'),('2 3+P\n','5\n'),'0:?\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminer/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminer-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
