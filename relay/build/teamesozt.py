import json
def japy(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n' 
wrap={'japy':japy}
labels={'japy':['JapyScript','lim-yuna/japyscript']}
def register(reg):
 reg('japy','python',['-B','/tools/teamesozt/main.py'],[('print(6 * 7)','42\n'),('x = 39\nprint(x + 3)\n','42\n'),(japy('abc"def\n'),'abc"def\n')],'github.com/lim-yuna/japyscript/tree/7f2cfac09ce52f958cbf8e136f6c35b9e971a982')
