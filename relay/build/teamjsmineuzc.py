import json
def walley(s):
 assert s.endswith('\n')
 return '(display '+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'walley':walley}
labels={'walley':['Walley','walley-language / QuickJS']}
def register(reg):
 reg('walley','qjs',['--std','--script','/tools/teamjsmineuzc-walley.js'],[('(display (* 6 7))','42\n'),('(def (sq x) (* x x)) (display (sq 8))','64\n')],'registry.npmjs.org/walley-language/0.3.29')
