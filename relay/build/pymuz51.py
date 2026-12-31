from pathlib import Path
import re
def taxi(s):
 assert "'" not in s
 literal=s.replace('\\','\\\\').replace('\n',r'\n').replace('\r',r'\r').replace('\t',r'\t')
 return "'"+literal+"""' is waiting at the Writer's Depot.
Go to Writer's Depot: west 1st left, 2nd right, 1st left, 2nd left.
Pickup a passenger going to the Post Office.
Go to the Post Office: north 1st right, 2nd right, 1st left.
Go to the Taxi Garage: north 1st right, 1st left, 1st right.
"""
def kotlin_taxi(s):
 assert '"""' not in s and not s.endswith('"') and '\n' not in s
 t=s.replace('$','$'+'{dl}').replace("'",'$'+'{sq}')
 decl=r'val dl="\$";val sq="\u0027";'
 for i in (512,128,32,8):
  run=chr(92)*i
  if run not in t:continue
  k='b'+str(i)
  decl+='val '+k+'="""'+run+'""";'
  t=t.replace(run,'$'+'{'+k+'}')
 return 'fun main(){'+decl+'val message: String = """'+t+'""";print(message)}\n'
wrap={'taxi':taxi}
labels={'taxi':['Taxi','BigZaphod Taxi C++ / WASI']}
def register(reg):
 path=Path(__file__).with_suffix('')
 a,b=1,1
 expect=[]
 for _ in range(30):
  expect.append('%d.000000'%a)
  a,b=b,a+b
 reg('taxi','pymuz51',[],[((path/'fib.taxi').read_text(),' '.join(expect)+' '),(taxi('Hello, World!'),'Hello, World!'),(taxi('x"y\\z\nA\n'),'x"y\\z\nA\n')],'github.com/BigZaphod/Taxi/tree/61383585546668901e77287334ab454426e6f148')

from goteaml import line
def ypsh_taxi(s):
 t=line(s)
 assert t.isascii() and '\\(' not in t and '\n' not in t
 ops=''
 for ch in ('\\',' ', '"',"'","{","}",'[',']','$',';','#'):
  if ch not in t or (ch not in '\\\"\'' and t.count(ch)<12):continue
  marker=next((x for x in '~^!@|?+,:*<>/GHIJKLMNOPQRSTUVWYZ' if x not in t),None)
  if marker is None:
   marker='qq'+str(ord(ch))+'vv'
   while marker in t: marker+="v"
  t=t.replace(ch,marker)
  q=r'\x%02x'%ord(ch) if ch in '\\\"\'' else ch
  ops+=".replace('"+marker+"','"+q+"')"
 return ("print('"+t+"'"+ops+")\n").replace(chr(96),r'\x60')
