import json
def trestle(s):
 assert not any(c in s for c in '\b\f')
 return '(try (throw '+json.dumps(s,ensure_ascii=False)+') (lambda (msg) (display msg)))\n'
wrap={'trestle':trestle}
labels={'trestle':['Trestle','peterkelly/trestle / QuickJS']}
tests=[('(display (* 6 7))','42'),('(try (throw 7) (lambda (n) (display (+ n 4))))','11')]
def register(reg):
 reg('trestle','qjs',['--std','--script','/tools/teamjsmineqtj-trestle.js'],tests,'github.com/peterkelly/trestle/tree/a041e66ff2a2ef0dbaea3ec296316d4f9e26c9e9')
