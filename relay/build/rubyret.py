import json
def reticular(s):
 return json.dumps(s,ensure_ascii=False)+'o;\n'
wrap={'reticular':reticular}
labels={'reticular':['Reticular','Independent Ruby interpreter (grid subset)']}
def register(reg):
 reg('reticular','ruby',['--disable-gems','/tools/rubyret/main.rb'],[('v\n>67*p;','42\n'),('34-o;','-1'),(reticular('hi"🐍\\\n'),'hi"🐍\\\n')],'github.com/ConorOBrien-Foxx/reticular')
