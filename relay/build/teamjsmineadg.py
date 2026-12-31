import json
from pathlib import Path
def asharp(s):
 assert s.endswith('\n') and not set(s)&set('"\r\u2028\u2029')
 body=s[:-1].replace(r'\n',r'\" "n').replace('\n',r'\n')
 return 'import io from "io"; import string from "string"; io.print (string.join "" ["'+body+'"]);\n'
wrap={'asharp':asharp}
rows=[('asharp','A# (Asbjørn Hegdahl)','asharp',('import io from "io"; io.print (6 * 7);','42\n'),('import io from "io"; let add a b = a + b; io.print (add 3 5);','8\n'),'let bad = ;')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineadg/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineadg-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
import teamjsfw
def nepaliko(s):
 return teamjsfw.nepaliko(s).replace("'",r"\u0027").replace('"',"'")
wrap.update(nepaliko=nepaliko)
