import json
def ail(s):
 assert s.endswith('\n')
 return json.dumps([['print',s[:-1]]],separators=(',',':'))+'\n'
def damavand(s):
 assert s.endswith('\n')
 return 'print '+ascii(s[:-1])+'\n'
wrap={'ail':ail,'damavand':damavand}
labels={'ail':['AIL','tou2/AIL'],'damavand':['DAMAVAND','Artin-khodayari/DAMAVAND-lang']}
def register(reg):
 for n,tests in {
 'ail':[('[["print",["mul",6,7]]]','42\n'), ('[["var_decl","x",5],["print",["add",["get","x"],3]]]','8\n'),(ail('abc\ndef\n'),'abc\ndef\n')],
 'damavand':[('a = 7 print a * 6','42\n'),('x = 2 while (x > 0) {print x x = x - 1}','2\n1\n'),(damavand('a "b\'c\\d\nx()\n'),'a "b\'c\\d\nx()\n')]}.items():
  reg(n,'python',['-B','/tools/pyad34/run.py',n],tests,'github.com/'+labels[n][1])
