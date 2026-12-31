import json
def santalang(s):
 assert s.endswith('\n')
 return 'puts('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'santalang':santalang}
labels={'santalang':['santa-lang','eddmann/santa-lang-prancer / QuickJS']}
def register(reg):
 reg('santalang','qjs',['--std','--script','/tools/teamjsmineqtc-santalang.js'],[('let twice = |x| x*2; puts(twice(21));','42\n'),('puts(sum([1,2,3,4]));','10\n')],'github.com/eddmann/santa-lang-prancer/tree/b6048e53098b0feb71149239153f44c99258d079')
