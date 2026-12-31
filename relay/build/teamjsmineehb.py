import json
def say(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'hyogen':say}
labels={'hyogen':['Hyogen','tikhiy/Hyogen / QuickJS']}
tests=[('print 6 * 7','42\n'),("print 'hello' + ' world'",'hello world\n')]
def register(reg):
 reg('hyogen','qjs',['--std','--script','/tools/teamjsmineehb-hyogen.js'],tests,'github.com/tikhiy/Hyogen/tree/0acf7cda82cd54f0419407db7ae88ead73af71f9')
