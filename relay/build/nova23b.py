import json
def unit(body,defs=''):
 return 'package relay;\n'+defs+'\nmethod main() {\n'+body+'\n}\n'
def encode(s):
 if not s.endswith('\n'):raise ValueError('Plaid printLine needs final newline')
 return unit('printLine('+json.dumps(s[:-1],ensure_ascii=False)+');')
wrap={'plaid':encode}
labels={'plaid':['Plaid','Plaid function values, methods and strings / CPython WASI']}
controls=[(unit('greet("World");','var suffix = "!"; var greet = fn (x) => printLine(x + suffix);'),'World!\n'),(unit('printLine("012345".substring(2,5)); printLine("abc".substring(1));'),'234\nbc\n'),(unit('printLine(add(7,12));','var add = fn (x,y) => x + y;'),'19\n'),(encode('a\\b"c\n\t\n'),'a\\b"c\n\t\n')]
def register(reg):
 reg('plaid','python',['-B','/tools/nova23b.py'],controls,'github.com/plaidgroup/plaid-lang/tree/7662acbddcf0db840ff209e4e4a85e08acf40e45/compilerTests/coreExamples')
