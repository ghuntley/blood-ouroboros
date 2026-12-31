from json import dumps
def ana(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'require "std/io". io→Outln ['+dumps(s,ensure_ascii=False)+'].\n'
wrap={'ana':ana}
labels={'ana':['ANA','voidwyrm-2/ana']}
def register(reg):
 reg('ana',"teamrustgd",[],[('require "std/io". io→Outln [6*7].', '42\n'), ('require "std/io". io→Outln ["Hi"].', 'Hi\n'), ('require "std/io". io→Outln ["a\\nb"].', 'a\nb\n')],'github.com/voidwyrm-2/ana')
