import json
def prog(s):return 'program sample; import Strings;\nVoid main() { '+s+' }\n'
def encode(s):
 if getattr(s,'payload',None):
  a,b=s.split('INSERT TO CONSOLE AS ASCII: ')
  _,tail=b.split(' ]',1)
  return prog('String text = '+json.dumps(s.payload)+'; putStr('+json.dumps(a+'INSERT TO CONSOLE AS ASCII: ')+'); for i in [0..length(text)-1] { putStr(string(Int(getIndex(text,i)))); putStr(" "); } putStr('+json.dumps(']'+tail)+');')
 return prog('putStr('+json.dumps(s,ensure_ascii=False)+');')
wrap={'kaya34':encode}
labels={'kaya34':['Kaya','Kaya integer and string expressions, range iteration and guarded blocks / CPython WASI']}
controls=[(prog('String t = "AX"; for j in [0..length(t)-1] { putStr(string(Int(getIndex(t,j)))); putStr("/"); }'),'65/88/'),(prog('putStr(string(6*7));'),'42'),(prog('for i in [2..4] { putStrLn(string(i)); }'),'2\n3\n4\n'),(prog('for i in [1..5] { if (i%2 == 0) { putStr(string(i)); } }'),'24'),(encode('a"\\\nb'),'a"\\\nb')]
negative=prog('putStr(string(unknown));')
def register(reg):reg('kaya34','python',['-B','/tools/arc49734a/run.py'],controls,'rosettacode.org/w/index.php?title=FizzBuzz&oldid=423503#Kaya')
