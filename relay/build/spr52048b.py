import json
D='__INSERT_TABLE__'
def emit(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in '"\n') and '%%' not in s
 return 'putmess "'+s[:-1]+'"\n'
wrap={'unif48':emit}
labels={'unif48':['Uniface','ProcScript numeric variables and message frame subset / qjs']}
def register(reg):
 reg('unif48','qjs',['--std', '--script', '/tools/spr52048b.js'],controls,'docs.rocketsoftware.com/r/uniface2_104/en-us/hil1665702649700')
controls=[('variables\nnumeric n\nendvariables\nn = 3 * 4\nputmess "n=%%n%%%"', 'n=12\n'), ('variables\nnumeric n\nendvariables\nn = 40 - 5\nputmess n', '35\n'), ('putmess "fox"\nputmess "cub"', 'fox\ncub\n')]
negative='putmess missing'
