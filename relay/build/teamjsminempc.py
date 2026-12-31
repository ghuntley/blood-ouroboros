from pathlib import Path
import json
def ms2(s):
 assert s.endswith('\n') and s.isascii()
 return '"'+s[:-1].replace(chr(92),chr(92)*2).replace('"',chr(92)+'"')+'";\n'
wrap={'ms2':ms2}
rows=[('ms2','MS2','ms2',('6 * 7;', '42\n'),('let x = 4; x + 5;', '9\n'),'let ;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempc/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempc-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
