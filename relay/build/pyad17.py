def cicinlang(s):
 assert s.endswith('\n')
 parts=["'"+t+"'" for t in s[:-1].split("'")]
 return 'print('+""" + "'" + """.join(parts)+');\n'
wrap={'cicinlang':cicinlang}
labels={'cicinlang':['Cicinlang','tajwarfarhan48/cicinlang']}
def register(reg):
 reg('cicinlang','python',['-B','/tools/pyad17/run.py'],[('var n = 6; print(n * 7);','42\n'),('print(2+3);','5\n'),(cicinlang('a"b\nc\'d\n'),'a"b\nc\'d\n')],'github.com/tajwarfarhan48/cicinlang')
