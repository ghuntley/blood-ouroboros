def bprog(s):
 assert ' '.join(s.split())+'\n'==s and '"' not in s.split()
 return '" '+s[:-1]+' "\n'
wrap={'bprog':bprog}
labels={'bprog':['BPROG','oysteinqvigstad/stack-based-interpreter']}
def register(reg):
 reg('bprog','teamrustnj',[],[('6 7 *','42\n'),('" hello world "','hello world\n'),('1 2 +','3\n'),('1 2 swap -','1\n')],'github.com/oysteinqvigstad/stack-based-interpreter')
