import json
def emit(s):
 assert s.isascii()
 return '(display '+json.dumps(s)+')\n'
wrap={'qoppa':emit}
labels={'qoppa':['Qoppa','Lexical operatives, environment evaluation, arithmetic and list primitives / CPython WASI']}
negative='(display ((vau (x y) _ x) 1))'
def register(reg):
 reg('qoppa','python',['-B','/tools/arc49755f/main.py'],[
 ('(display ((vau (x) e (eval e x)) (* 6 7)))','42'),
 ('(display ((vau (x) _ x) unevaluated))','unevaluated'),
 ('(display ((vau (x) _ ((vau () _ x))) 17))','17'),
 ('(display (car (cons 8 ())))','8'),
 (emit('word\n'),'word\n')],'github.com/timfel/qoppy/blob/690c797bc670838d93d0a9e869ef27c36e39837f/qoppa-language.scm')
