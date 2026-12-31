from pathlib import Path
import json
def crayon(s):
 assert s and s.isascii() and s.isprintable() and s.strip(' ')==s
 return '"'+s.replace(chr(96),chr(96)*2).replace('"',chr(96)+'"')+'"q'
wrap={'crayon':crayon}
rows=[('crayon','Crayon','crayon',('6 7*q','42'),('3 5+q','8'),"'x'")]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmines/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmines-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
def cipherlang_safe(s):
 from teamjsmineadl import cipherlang
 return cipherlang(s).replace(chr(96),r'\x60')
