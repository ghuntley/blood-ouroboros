import json
def expression(op, a, b):
 return json.dumps(dict(object='PortableExpressions::Expression',operator=op,operands=[dict(object='PortableExpressions::Scalar',value=v) for v in [a,b]]),ensure_ascii=False,separators=(',',':'))+'\n'
def portableexpr(s):
 return expression('+',s[:1],s[1:])
wrap={'portableexpr':portableexpr}
labels={'portableexpr':['Portable Expressions','omkarmoghe/portable_expressions']}
def register(reg):
 reg('portableexpr','ruby',['--disable-gems','/tools/rubype/main.rb'],[(expression('*',6,7),'42'),(expression('-',21,2),'19'),(portableexpr('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/omkarmoghe/portable_expressions')
