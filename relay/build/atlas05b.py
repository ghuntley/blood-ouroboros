import json
def encode(s):
    assert s.isascii()
    return '(define $main (lambda [$args] (write '+json.dumps(s)+')))\n'
wrap={'egison':encode}
labels={'egison':['Egison','Egison original syntax functional subset / CPython WASI']}
def show(e):
    return '(define $main (lambda [$args] (write (show '+e+'))))\n'
controls=[
 ('(define $fact (lambda [$n] (if (eq? n 0) 1 (* n (fact (- n 1))))))\n'+show('(fact 6)'),'720'),
 ('(define $offset (lambda [$x] (lambda [$y] (+ x y))))\n'+show('((offset 35) 7)'),'42'),
 (show('[(+ 1 2) (* 3 4) (eq? 0 1) args]'),'[3 12 #f {}]'),
 (encode('a "\\$x \t\n'),'a "\\$x \t\n')]
def register(reg):
    reg('egison','python',['-B','/tools/atlas05b/egison.py'],controls,'www.egison.org/manual/io.html')
