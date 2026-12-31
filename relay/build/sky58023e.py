import json
def encode(s):
 a,b=s.split('__INSERT_TABLE__')
 return 'S is ['+json.dumps(a)+',"__INSERT_TABLE__",'+json.dumps(b)+'], rf-princ(first(S)), rf-princ(first(rest(S))), rf-princ(first(last(S)))'
controls=[('N is *(2,+(3,4)), rf-princ(N)','14'), ('[H|T] is [1,4,7], rf-princ(+(H,first(T)))','5'),('L is tup("cat","dog","fox"), rf-princ(length(L)), rf-princ(first(rest(L)))','3dog'),('[X,X] is [9,9], rf-princ(-(X,1))','8')]
bad='[X,X] is [4,5], rf-princ(X)'
# registered
wrap={'relfun23':encode}
labels={'relfun23':['RELFUN','RELFUN Prolog-style ground goal evaluation, is binding, repeated variables, list and tail matching, nested functional calls, arithmetic and rf-princ subset / CPython WASI']}
def register(reg):reg('relfun23',"python",["-B","/tools/sky58023e.py"],controls,'publikationen.sulb.uni-saarland.de/bitstream/20.500.11880/25393/1/D_93_12.pdf')
