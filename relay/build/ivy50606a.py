import json
def emit(s):return '(Prnf "%s" '+json.dumps(s)+' 1)'
wrap={'cav06':emit}
labels={'cav06':['Cav𝚅','Array-call, memory and formatted print interpreter / QuickJS']}
def register(reg):
 reg('cav06','qjs',['--std','--script','/tools/ivy50606a.js'],[
 ('(Prnf "%d" (F 2 6 7) 1)','42'),
 ('(* 7 16)\n(Prnf "%d" (* 7) 1)','16'),
 ('(Prnf "ok" 5)\n(Prnf "%d" (* 5) 6)','ok2'),
 ('(F 1 10 3)\n(Prnf "%d" () 0)','13')
 ],'esolangs.org/wiki/Cav%F0%9D%9A%85')
bad=[b'(* 1 666)',b'(Prnf "%d" "T" 2)',b'(F 1 1']
