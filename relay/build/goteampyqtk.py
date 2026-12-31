import json,re
def pljey(s):
 assert s.endswith('\n')
 return '(+ "" '+re.sub(r'[()\s;]',lambda a:'\\u%04x'%ord(a.group()),json.dumps(s[:-1],ensure_ascii=False))+')\n'
wrap={'pljey':pljey}
labels={'pljey':['simple-pl (Jeyhun)','jeyhunzakarya/simple-pl']}
def register(reg):
 reg('pljey','python',['-B','/tools/goteampyqtk/pljey.py'],[('(var n 6) (* n 7)','42\n'),('(var n 1) (do (set n (+ n 2))) n','3\n'),(pljey('a "b" (f);\nc\\d\n'),'a "b" (f);\nc\\d\n')],'github.com/jeyhunzakarya/simple-pl')
