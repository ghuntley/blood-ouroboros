from json import dumps
def tapo(s):
 assert s.endswith('\n')
 return 'println('+dumps(s[:-1],ensure_ascii=False).replace('#{',chr(92)+'x23{')+')\n'
wrap={'tapo':tapo}
labels={'tapo':['TAPO','X4CE-Organization/TAPO']}
def register(reg):
 reg('tapo','python',['-B','/tools/minepy/tapo_run.py'],[('fn times(x, y) => x * y\nprintln(times(6, 7))','42\n'),('let x = 7\nprintln("count #{x + 4}")','count 11\n'),(tapo('a"\\#{x}\nb\n'),'a"\\#{x}\nb\n')],'github.com/X4CE-Organization/TAPO/tree/d0cbaf39b2d269bbb1d853a63e8c56b41c9d9f98')
