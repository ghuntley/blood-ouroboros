from pathlib import Path
import json
def weave(s):
 assert s.endswith('\n') and not set(s).intersection('\b\f\r')
 return 'flow main() -> text { return '+json.dumps(s[:-1],ensure_ascii=False)+' }\n'
wrap={'weave':weave}
rows=[('weave','Weave','weave',('flow main() -> bool { return contains("hello","ell") }\n','true\n'),('flow main() -> text { remember("k","forty-two") -> w: bool recall("k") -> v: text return "{v}" }\n','forty-two\n'),'flow main() -> text { return "broken }\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmineg/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmineg-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
