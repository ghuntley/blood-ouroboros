def oration(s):
 assert s.endswith('\n')
 items=s[:-1].split('__INSERT_TABLE__')
 assert len(items)<=2
 def part(z):
  return "bytes\\.fromhex('"+z.encode().hex()+"')\\.decode()"
 # Oration folds source to lowercase. Slot strings use hex and uppercase X separators.
 expr="+('__INSERT_TABLE__')\\.replace('x',chr(88))+".join(map(part,items))
 return "Inhale.\nListen.\nLiterally, "+expr+"\nThat's it.\n"
wrap={'oration':oration}
labels={'oration':['Oration','ConorOBrien-Foxx/Assorted-Programming-Languages']}
def register(reg):
 reg('oration','python',['-B','/tools/pyad45/run.py'],[("Start a function twice with n.\nBreathe.\nReturn n*2.\nI'm done.\nBreathe.\nListen.\nInvoke twice with 21.\nThat's it.\n",'42\n'),("Listen.\nCapture HeLLo!\nThat's it.\n",'hello\n'),(oration('a"b\'c\\d\nXx!!\n'),'a"b\'c\\d\nXx!!\n')],'github.com/ConorOBrien-Foxx/Assorted-Programming-Languages/tree/546d3a1bb77c58a4f0b21905b62f36a8628233fe/oration')
