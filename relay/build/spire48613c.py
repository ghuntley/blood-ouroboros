import re
def emit(s):
 assert s.isascii()
 return re.sub(r'[!/\\^v<>; @#`]',lambda m:'`'+m[0],s).replace('\n','#')+'@\n'
wrap={'semi2d':emit}
labels={'semi2d':['; ;;','Two-dimensional substitution grid, horizontal rewriting subset / CPython WASI']}
negative=(';abc;d@','incomplete substitution')
def register(reg):
 reg('semi2d','python',['-B','/tools/spire48613c/main.py'],[
 (';x;hi;xx@','hihi'),('AB!C#D@','AB\nD'),('Hello,` World`!@','Hello, World!'),('a v\n  >xy@','axy')],'esolangs.org/w/index.php?title=%3B_%3B%3B&oldid=175575')
