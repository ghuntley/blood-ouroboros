import json
from pathlib import Path
def alia(s):
 from teamjsminead import alia as encode
 text=encode(s)
 assert text.endswith(';\n')
 return text[:-2]+' ;\n'
def assistscript(s):
 assert s.startswith('output "') and s.endswith('" ;\n') and ' '.join(s.split())==s[:-1]
 return 'print '+s
wrap={'assistscript':assistscript,'alia':alia}
rows=[('assistscript','AssistScript','assistscript',('print (mul 6 7)','42\n'),('print (sub 100 20 (add 10 20))','50\n'),"print 'x")]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadc/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadc-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
