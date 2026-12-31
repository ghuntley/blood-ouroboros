import json,re
def pyla(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False).replace('$',r'\$')+' |> print;\n'
def orinvex(s):
 assert s.endswith('\n') and not re.search(r'\s+-\s+',s)
 return ''.join('print.ConsoleText('+chr(39)+line+chr(39)+')end\n' for line in s[:-1].split('\n'))
wrap={'pyla':pyla,'orinvex':orinvex}
labels={'pyla':['Pyla','bhavyasreepyla/pyla'],'orinvex':['Orinvex','splash12223/orinvex']}
def register(reg):
 reg('pyla','python',['-B','/tools/pymmp12/prun.py'],[('let x = 6; print(x * 7);\n','42\n'),('let f = fn(x) { x + 2 }; 3 |> f |> print;\n','5\n'),(pyla('a"b\n'),'a"b\n')],'github.com/bhavyasreepyla/pyla')
 reg('orinvex','python',['-B','/tools/pymmp12/orun.py'],[('define.n = 42.end\nprint.ConsoleText(data:Get.n)end\n','42\n'),('loop -- <true>.Repeat(2)\nprint.ConsoleText("go")end\nend\n','go\ngo\n'),(orinvex('a"b\n'),'a"b\n')],'github.com/splash12223/orinvex')
