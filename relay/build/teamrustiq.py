from json import dumps
def gate(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'println('+'"'+s.replace('\\','\\\\').replace('"','\\"')+'"'+')\n'
wrap={'gate':gate}
labels={'gate':['Gate','JamesOwenHall/gate']}
def register(reg):
 reg('gate',"teamrustiq",[],[('factor = 6\nprintln(factor * 7)', '42\n'), ('println("Hi")', 'Hi\n'), ('println("a\nb")', 'a\nb\n')],'github.com/JamesOwenHall/gate')
