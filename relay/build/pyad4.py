from json import dumps
import re
def darkx(s):
 assert s.endswith('\n') and '\r' not in s
 parts=re.split(r'(?<=\\)(?=[nt])',s[:-1])
 return '>>> '+' +++ '.join(dumps(p,ensure_ascii=False) for p in parts)+' ;;\n'
wrap={'darkx':darkx}
labels={'darkx':['DarkX','novalpramudia/DarkX']}
def register(reg):
 reg('darkx','python',['-B','/tools/pyad4/run.py'],[('::: x === 6 ;;\n>>> x ** 7 ;;','42\n'),('::: s === "Dark" ;;\n>>> s +++ "X" ;;','DarkX\n'),(darkx('q"\\n\\t\nabc\n'),'q"\\n\\t\nabc\n')],'github.com/novalpramudia/DarkX')
