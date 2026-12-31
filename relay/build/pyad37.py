def boomerang(s):
 assert s.startswith('"') and s.endswith('"\n') and '"' not in s[1:-2]
 return 'print <- ('+s[:-1]+',);\n'
wrap={'boomerang':boomerang}
labels={'boomerang':['Boomerang','johneastman/boomerang']}
def register(reg):
 reg('boomerang','python',['-B','/tools/pyad37/run.py'],[('print <- (6 * 7,);','42\n'),('a = 2; print <- (a + 5,);','7\n'),(boomerang('"a\\b\nc"\n'),'"a\\b\nc"\n')],'github.com/johneastman/boomerang')
