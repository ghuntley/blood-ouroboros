import json
def cowan52(s):
 return "(q-prim 'string-reverse string-reverse 1) (q-exec '(string-reverse "+json.dumps(s[::-1].replace('__ELBAT_TRESNI__','__INSERT_TABLE__'))+"))"
wrap={'cowan52':cowan52}
labels={'cowan52':['Queue','John Cowan Qlang 0.1 rotating operator queue and declared host primitive / CPython WASI']}
controls=[("(q-exec '(+ 2 3))",'5'),("(q-exec '(* + 2 3 5))",'25'),("(q-exec '(6 * 7))",'42'),(cowan52('ABC'),'ABC')]
negative="(q-exec '(+ 2))"
def register(reg):reg('cowan52','python',['-B','/tools/spr52052e/run.py'],controls,'vrici.lojban.org/~cowan/qlang.ss')
