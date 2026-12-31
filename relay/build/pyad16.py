from json import dumps
def cupcake_jackson(s):
 assert s.endswith('\n') and s.isascii()
 return 'print('+dumps(s[:-1])+');\n'
wrap={'cupcake_jackson':cupcake_jackson}
labels={'cupcake_jackson':['Cupcake (Dan Jackson)','hackdanismo/cupcake']}
def register(reg):
 reg('cupcake_jackson','python',['-B','/tools/pyad16/run.py'],[('function twice(n) { return n * 2; } print(twice(21));','42\n'),('let a = [1, 2, 3]; print(a[2]);','3\n'),(cupcake_jackson('a"b\n{x}\n'),'a"b\n{x}\n')],'github.com/hackdanismo/cupcake')
