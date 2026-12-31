from goteaml import line
def logic(s):
 t=line(s)
 assert '\n' not in t and not t.startswith('"') and not t.endswith('"')
 return 'show me "'+t+'"\n'
wrap={'logicme':logic}
labels={'logicme':['LogicLang','MehulAgrawal26/LogicLang']}
def register(reg):
 reg('logicme','python',['-B','/tools/goteamgl/l.py'],[('create variable n = 6\nmultiply 7 by n\nshow me n','42\n'),('repeat 2\nshow me "a"\nend loop','a\na\n')],'github.com/MehulAgrawal26/LogicLang')
