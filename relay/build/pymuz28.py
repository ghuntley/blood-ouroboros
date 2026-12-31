from goteaml import line
from json import dumps
def pyyo(s):
 t=line(s)
 assert '\r' not in t
 return 'say '+dumps(t,ensure_ascii=False)+'\n'
wrap={'pyyo':pyyo}
labels={'pyyo':['YO (Yogesh Taparia)','yogeshsince2023/yo-lang']}
def register(reg):
 reg('pyyo','python',['-B','/tools/pymuz28/start.py'],[('make n = 6\nsay n * 7\n','42\n'),('task greet(name) {\n say "hello " + name\n}\ngreet("Alice")\n','hello Alice\n'),(pyyo('x"y\\Z\nA\n'),'x"y\\Z\nA\n')],'github.com/yogeshsince2023/yo-lang')
