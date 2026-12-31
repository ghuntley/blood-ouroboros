import json
def myancode_single(s):
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22').replace(chr(39),r'\x27').replace(chr(96),r"\x60").replace(" ",r"\x20")
 return "ပြောပါ '"+t+"'\n"
def warden(s):
 assert '"' not in s and s.endswith('\n')
 return 'fn main() uses io.print { print("'+s[:-1]+'") }\n'
wrap={'warden':warden}
labels={'warden':['Warden','Rhylanscript/warden']}
def register(reg):
 reg('warden','teamrustuzwarden',[],[('fn main() uses io.print { print(6 * 7) }','42\n'),('fn main() uses io.print { print(1 < 2 && 3 > 2) }','true\n'),(warden('Hi\n'),'Hi\n')],'github.com/Rhylanscript/warden')
