import json
def emit(s):
    return '(bind-func send (lambda () (printf "%s" '+json.dumps(s)+')))\n(send)\n'
cases=[('(bind-func mul (lambda (a:i64 b:i64) (* a b))) (println (mul 6 7))','42\n'),('(bind-func choose (lambda (a:i64) (if (< a 0) (- 0 a) a))) (println (choose -3))','3\n'),('(bind-func sum (lambda (a:i64) (printf "y=%lld" (+ 2 a)))) (sum 12)','y=14'),(emit('A%\n'),'A%\n')]
bad=[b'(missing 2)',b'(bind-func f (lambda (x:i64) x)) (f "hi")']

wrap={'extempore':emit}
labels={'extempore':['Extempore','Extempore xtlang typed bind-func and printf subset / CPython WASI']}
def register(reg):
    reg('extempore','python',['-B','/tools/arc49700f/main.py'],cases,'extemporelang.github.io/reference/tutorial/')
