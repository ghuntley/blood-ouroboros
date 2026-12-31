import json
def ins(t,src='const_int_operand',cond=''):
 return '(define_insn "movsi" [(set (match_operand:SI 0 "register_operand" "=r") (match_operand:SI 1 "'+src+'" "i"))] "'+cond+'" '+json.dumps(t)+')\n'
def enc(s):
 assert '7' in s
 return ins(s.replace('%','%%').replace('7','%c1',1))
wrap={'gccmd19':enc}
labels={'gccmd19':['GCC Machine Description','RTL instruction selection and percent directives for a fixed SET test / CPython WASI']}
controls=[(ins('mov %1, %0'),'mov #7, r0'),(ins('%n1 %% %c1'),'-7 % 7'),(ins('no','register_operand')+ins('yes %='),'yes 0'),(ins('x',cond='0')+ins('y'),'y')]
reject=ins('%c0')
def register(reg):reg('gccmd19','python',['-B','/tools/spr52019g/main.py'],controls,'gcc.gnu.org/onlinedocs/gccint/Output-Template.html')
