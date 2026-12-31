from json import dumps
def minipas(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'program p;begin writeln('+dumps(s,ensure_ascii=False)+');end.\n'
wrap={'minipas':minipas}
labels={'minipas':['MiniPas','HomeInside/minipas']}
def register(reg):
 reg('minipas',"teamrustlp",[],[('program p;begin writeln("ans",pow(2,3));end.', 'ans 8\n'), ('program p;begin writeln("Hi");end.', 'Hi\n'), ('program p;begin writeln("a\\nb");end.', 'a\nb\n')],'github.com/HomeInside/minipas')
