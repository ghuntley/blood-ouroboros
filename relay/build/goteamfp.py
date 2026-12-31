from goteaml import line
from json import dumps
def shengsiong(s):return 'print '+dumps(line(s),ensure_ascii=False)+'\n'
def liu(s):
 t=line(s)
 undo=[]
 for n in (4096,256,16,4,1):
  old=chr(92)*n
  if old not in t:continue
  marker='~LU'+str(n)+'~'
  assert marker not in t
  t=t.replace(old,marker)
  undo.append((marker,n))
 t=dumps(t,ensure_ascii=False)
 for m,n in undo:
  repl='join(map(fn(x) -> '+dumps(chr(92))+', range('+str(n)+')), "")'
  t='join(split('+t+', "'+m+'"), '+repl+')'
 return 'print('+t+')\n'
wrap={'liu':liu,'shengsiong':shengsiong}
labels={'liu':['流 (Liu)','JFGAtlas/liu-lang'],'shengsiong':['ShengSiong','thephilcoulson/shengsionglang']}
def register(reg):
 for n,f,t in [('liu','lrun','print([6, 12, 24] |> sum)'),('shengsiong','srun','store tampines\nproduct milk { price: 1, category: "dairy" }\nstock 50 units of milk at tampines\nsell 8 units of milk at tampines\nprint inventory(milk, tampines)')]:
  reg(n,'python',['-B','/tools/goteamfp/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])
