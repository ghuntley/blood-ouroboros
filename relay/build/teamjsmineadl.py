import json
from pathlib import Path
def cipherlang(s):
 body=json.dumps(s,ensure_ascii=True)[1:-1].replace(r'\"',r'\x22').replace("'",r'\x27')
 return "print '"+body+"';\n"
wrap={'cipherlang':cipherlang}
rows=[('cipherlang','CipherLang','cipherlang',('set int x = 6; print x * 7;','42'),('if (4 > 1) { print "yes"; }','yes'),'print 7 + ;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadl/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadl-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
