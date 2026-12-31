def program(expr):
 return 'Include "../lib/stdio.g".\nDefine main := fun(unique stdin:stdin_t).\n dec stdin\n'+expr+' Z.\n'
def emit(s):
 assert s.isascii() and '\0' not in s
 ops=[]
 for i,part in enumerate(s.split('"')):
  if i:ops.append('(print_char Cdq)')
  if part:ops.append('(print_string "'+part+'")')
 return program(''.join('let v%d = %s in\n'%(i,op) for i,op in enumerate(ops)))
wrap={'guru58040':emit}
labels={'guru58040':['guru','Strict let terms and typed stdio applications / CPython WASI']}
cases=[(program('let x = (string_app "ab" "cd") in let r = (println_string x) in'),'abcd\n'),(program('let n = (S (S Z)) in let r = (print_nat n) in'),'SSZ'),(program('let c = (stringc CM stringn) in let r = (print_string c) in'),'M'),(emit('a"b\n'),'a"b\n')]
bad=[program('let x = (print_char Z) in'),program('let x = (print_string missing) in'),program('let x = (S "ab") in')]
def register(reg):reg('guru58040','python',['-B','/tools/sky58040d/main.py'],cases,'code.google.com/archive/p/guru-lang/source/default/source')
