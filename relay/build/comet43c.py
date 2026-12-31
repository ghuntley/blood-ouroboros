import json
def ml(s):
 assert s.isascii()
 return 'io__print_string '+json.dumps(s)+';;\n'
wrap={'camllight43':ml}
labels={'camllight43':['CAML Light','Local Caml Light qualified IO and functional core / CPython WASI']}
controls=[('let twice a = a ^ a;; io__print_endline (twice "AB");;','ABAB\n'),('let f x y = x*y+3;; io__print_int (f 4 5);;','23'),('let x=3;; let add n=x+n;; let x=7;; print_int (add 2);;','5'),(ml('a"b\n'),'a"b\n')]
def register(reg):reg('camllight43','python',['-B','/tools/comet43c/ml.py'],controls,'caml.inria.fr/pub/docs/manual-caml-light/node3.3.html')
