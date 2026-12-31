def toster(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s
 return '"'+s[:-1]+'" -> Print\n'
wrap={'toster':toster}
labels={'toster':['TOSTER','tixonochekAscended/TOSTER']}
def register(reg):
 reg('toster','python',['-B','/tools/teamesop/main.py'],[('3 + 10 => a\na -> Print\n','13\n'), ('"Hello, World!" -> Print\n','Hello, World!\n')],'github.com/tixonochekAscended/TOSTER/tree/d7e1c10c4a6b4f64c699c067e17f2381e6b797ea')
