import json
def minibus(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
def novavm(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False).replace('$',chr(92)+'$')+');\n'
wrap={'minibus':minibus,'novavm':novavm}
labels={'minibus':['Mini (Busrahser)','busrahser/mini-interpreter'],'novavm':['Nova (Anushka)','anushkagupta200615-jpg/NOVA-interpreter']}
def register(reg):
 for n,s,t in [('minibus','fun make_adder(x) {return fun(y) {return x+y}} let f=make_adder(5) print(f(3))','8\n'),('novavm','let name = "world"; print("Hello, ${name.toUpperCase()}!");','Hello, WORLD!\n')]:
  reg(n,'python',['-B','/tools/pymmp5/'+n+'/run.py'],[(s,t),('print(6*7);','42\n'),(wrap[n]('a"b\n'),'a"b\n')],'github.com/'+labels[n][1])
