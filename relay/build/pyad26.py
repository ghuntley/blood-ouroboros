from json import dumps
def axon_iliya(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'axon_iliya':axon_iliya}
labels={'axon_iliya':['Axon (R. Iliya)','R-iliya/Axon']}
def register(reg):
 reg('axon_iliya','python',['-B','/tools/pyad26/run.py'],[('let x = 6; print(x * 7);','42\n'),('print(2+3);','5\n'),(axon_iliya('a"b\nc\n'),'a"b\nc\n')],'github.com/R-iliya/Axon')
