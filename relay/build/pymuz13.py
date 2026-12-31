from goteaml import line
from json import dumps
def yapp(s):
 t=line(s)
 assert '"""' not in t and not t.endswith('"')
 if '{' in t:t=t.replace('{','{{').replace('}','}}')
 return 'spit """'+t+'"""\n'
def vibecode(s):
 assert '@{' not in s
 return 'out('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'yapp':yapp,'vibecode':vibecode}
labels={'yapp':['YAPP','ConfusedFace/Yapp'],'vibecode':['VibeCodeLang','GussApenass/vibecodelang']}
def register(reg):
 reg('yapp','python',['-B','/tools/pymuz13/ya.py'],[('vibe x = 6\nspit x mult 7\n','42\n'),('spit "hello" add "!"\n','hello!\n'),(yapp('a{b}c\n'),'a{b}c\n')],'github.com/ConfusedFace/Yapp')
 reg('vibecode','python',['-B','/tools/pymuz13/vb.py'],[('var n: number > 6\nout(n * 7)\n','42\n'),('var name: string > "Bob"\nout("Hi @{name}")\n','Hi Bob\n'),(vibecode('q"\\\nx\n'),'q"\\\nx\n')],'github.com/GussApenass/vibecodelang')
