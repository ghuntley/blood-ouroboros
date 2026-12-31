from json import dumps
def compo(s):
 return 'COMPONENT {ENTRYPOINT} Main; BEGIN WRITE('+dumps(s,ensure_ascii=False)+') END Main;\n'
def lumina(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() -> void { io.println(r"'+s.replace('"',r'"+"\"" +r"')+'") }\n'
def skit(s):
 assert s.strip()==s and '\n' not in s and '\r' not in s
 text=s.replace('\\','\\\\').replace('*','\\*').replace(chr(96),chr(92)+chr(96))
 return 'Set ready.\nJump to Scene when ready.\n Waiting\n~ Scene ~\n '+text+'\n'
wrap=dict(compo=compo,lumina=lumina,skit=skit)
rows=[
 ('compo','Composita','@composita/system','github.com/Composita/system',('COMPONENT {ENTRYPOINT} Main; BEGIN WRITE(6*7) END Main;','42'),('COMPONENT {ENTRYPOINT} Main; BEGIN WRITE("x");WRITE("y") END Main;','xy'),'COMPONENT {ENTRYPOINT} Main; BEGIN WRITE(() END Main;'),
 ('lumina','Lumina','lumina-lang','github.com/nyigoro/lumina-lang',('fn main() -> void { io.println(6*7) }','42\n'),('fn main() -> void { io.println("a"+"b") }','ab\n'),'fn main() -> void { io.println(() }'),
 ('skit','Skitscript','@skitscript/parser-nodejs / @skitscript/interpreter-nodejs','github.com/skitscript/interpreter-nodejs',('Set ready.\nJump to Scene when ready.\n Waiting\n~ Scene ~\n **Hello**','Hello'),('Clear ready.\nJump to Scene when ready.\n Waiting\n~ Scene ~\n Hello','Waiting'),'jump to missing.'),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsy-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
