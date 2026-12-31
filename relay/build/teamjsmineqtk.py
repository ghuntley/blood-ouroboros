import json
def qbsk(s):
 assert s.endswith('\n') and not any(c in s for c in '\b\r\f')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False).replace('{','{{').replace('}','}}')+')\n'
wrap={'qbsk':qbsk}
labels={'qbsk':['QBSK','9mirx0r/qbsk / QuickJS']}
tests=[('var x = 6\nprint(x * 7)\n','42\n'),('print(str([1, 2] * 2))\n','[1, 2, 1, 2]\n')]
def register(reg):
 reg('qbsk','qjs',['--std','--script','/tools/teamjsmineqtk-qbsk.js'],tests,'github.com/9mirx0r/qbsk/tree/5acc1062e1779b405c48774f42fa8f238801099c')
