from json import dumps
NS='https://linkedlang.org/ns#'
def node(kind, **properties):
 return {'@type':NS+kind,**{NS+k:v for k,v in properties.items()}}
def literal(kind,value):
 return {'@type':NS+kind,'@value':value}
def render(expr):
 return dumps(node('Code',content=node('Output',object=expr)),ensure_ascii=False,separators=(',',':'))+'\n'
def linkedlang(s):
 return render(literal('String',s))
wrap={'linkedlang':linkedlang}
labels={'linkedlang':['Linked Lang','Bokume2/linked_lang']}
def register(reg):
 num=lambda v:literal('Number',v)
 reg('linkedlang','ruby',['--disable-gems','/tools/rubyrt/main.rb'],[(render(node('Mul',lop=num(6),rop=num(7))),'42'),(render(node('Sub',lop=num(21),rop=num(2))),'19'),(linkedlang('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/Bokume2/linked_lang')
