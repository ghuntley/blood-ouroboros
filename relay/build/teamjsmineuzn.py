import json
def zcomp(s):
 assert s.endswith('\n') and '/*' not in s and r'\u{' not in s
 return 'log("" ++ '+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'zcomp':zcomp}
labels={'zcomp':['Z','@zlanguage/zcomp 0.6.2 / QuickJS']}
examples=[('log(2 pow 6)\n','64\n'),('log(2 ^ 3 ^ 3)\n','512\n'),('log("abc" ++ "xyz")\n','abcxyz\n')]
def register(reg):
 reg('zcomp','qjs',['--std','--script','/tools/teamjsmineuzn-zcomp.js'],examples,'registry.npmjs.org/@zlanguage/zcomp/0.6.2')
