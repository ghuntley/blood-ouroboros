
import json
def encode(s):
 if hasattr(s,'source'):
  return 'for (ch in scalarValues('+json.dumps(s.source,ensure_ascii=False)+')) { println(concat("WRITE -4 ", ch)); }\n'
 return 'print('+json.dumps(s,ensure_ascii=False)+');\n'
controls=[('Integer x = 7;\nprintln(x * 6);','42\n'),('for (v in scalarValues("Ab")) { print(concat(v,":")); }','65:98:'),('String name = "cat";\nprint(concat(name,len(name)));','cat3'),('print(chr(97));','a')]
bad=['print(unknown);','Integer n = "abc";']

wrap={'syllad32':encode}
labels={'syllad32':['Syllad','Syllad declarations and pure output loops / CPython WASI']}
def register(reg):
 reg('syllad32','python',['-B','/tools/ivy50632b/main.py'],controls,'esolangs.org/w/index.php?title=Syllad&oldid=93522')
