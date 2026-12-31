def encode(s):
 assert s.isascii() and s.endswith('\n') and '\0' not in s
 return '(prn "'+s[:-1].translate({34:'\\"',92:'\\\\',10:'\\n',9:'\\t'})+'")\n'
wrap={'jasper':encode}
labels={'jasper':['jasper','ema-fox/jasper evaluator subset / CPython WASI']}
def register(reg):
 reg('jasper','python',['-B','/tools/atlas38c/jasper.py'],[
 ("(prn (map [+ _ 1] '(1 2 3)))",'(2 3 4)\n'),
 ('(def sq (n) (* n n)) (prn (join (map sq (list 2 3 4)) ":"))','4:9:16\n'),
 ('(prn (let n 8 (map [str n _] "abc")))','(8a 8b 8c)\n'),
 ('(prn (if 0 "yes" "no")) (prn (if (list) "yes" "no"))','yes\nno\n'),
 ('(prn (map (fn (x y) (+ x y)) (list 1 2 3) (list 4 5)))','(5 7)\n'),
 (encode('Quote:"\nTab:\t!\n'),'Quote:"\nTab:\t!\n')],
 'github.com/ema-fox/jasper/tree/e53e3e14f9e1ccbaaab9747fd51e1c5bd58a5f49')
