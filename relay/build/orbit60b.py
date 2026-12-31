import json
def fusion(s):
 assert s.endswith('\n')
 return 'string message = '+json.dumps(s[:-1],ensure_ascii=False)+'\nprint(message)\n'
wrap={'fusionscript':fusion}
labels={'fusionscript':['Fusionscript','PSTF Fusionscript independent subset / Python WASI']}
def register(reg):
 reg('fusionscript','python',['-B','/tools/orbit60b/run.py'],[('for (int i = 0; i < 3; i++)\n    print(i)\n','0\n1\n2\n'),('int p = 6\nvar q = 7\nif (q > p)\n    print(p * q)\n','42\n'),('var count = 1\nwhile (count < 3)\n    print(count)\n    count++\n','1\n2\n'),(fusion('abc "q"\\z\nnext\n'),'abc "q"\\z\nnext\n')],'esolangs.org/w/index.php?title=Fusionscript&oldid=149355')
