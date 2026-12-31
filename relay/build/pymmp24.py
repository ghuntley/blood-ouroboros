import json
def plainenglish(s):
 assert s.endswith('\n\n') and not any(c in s for c in '“”‘’')
 parts=s[:-2].split("'")
 expr="'"+parts[0]+"'"
 for part in parts[1:]:
  expr="Add(Add("+expr+",\"'\"),'"+part+"')"
 return "Print("+expr+")\n"
def minivaughn(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+');\n\n'
wrap={'plainenglish':plainenglish,'minivaughn':minivaughn}
labels={'plainenglish':['PlainEnglish','Asit07/PlainEnglish'],'minivaughn':['Mini (vaughnponcee)','vaughnponcee/mini-vm']}
def register(reg):
 reg('plainenglish','python',['-B','/tools/pymmp24/prun.py'],[('Print(Multiply(6, 7))\n','42\n\n'),('Print(Add("a", "b"))\n','ab\n\n'),(plainenglish('a"b\'c\n\n'),'a"b\'c\n\n')],'github.com/Asit07/PlainEnglish')
 reg('minivaughn','python',['-B','/tools/pymmp24/mrun.py'],[('fn twice(x) {return 2 * x;}\nprint(twice(21));\n','42\n'),('let a = [1,2]; push(a, 5); print(a[2]);\n','5\n'),(minivaughn('a"b\n'),'a"b\n')],'github.com/vaughnponcee/mini-vm')
