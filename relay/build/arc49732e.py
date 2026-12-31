
import json
def ex(s):return 'fun main() {\n'+s+'\n}\n'
def encode(s):
 assert s.endswith('\n') and '\r' not in s and not any(c in s for c in '\ue000\ue001')
 t=json.dumps(s[:-1],ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')
 return ex('println('+t+')')
controls=[(ex('val n = 7\nprintln(n * 6)'),'42\n'),(ex('for i in 1..4 {\nprintln("{i}!")\n}'),'1!\n2!\n3!\n'),(ex('val x = 15\nprintln(x % 4)'),'3\n'),(encode('abc {}\n'),'abc {}\n')]
bad=[ex('println(unknown)'),ex('val a = 1\nval a = 2')]

wrap={'hica32':encode}
labels={'hica32':['Hica','Hica range loops and expression subset / CPython WASI']}
def register(reg):
 reg('hica32','python',['-B','/tools/arc49732e/main.py'],controls,'rosettacode.org/w/index.php?title=Category:Hica&oldid=406965')
