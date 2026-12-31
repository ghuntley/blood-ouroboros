import json
def vladx(s):
 assert s.endswith('\n')
 return 'печать('+json.dumps(s[:-1],ensure_ascii=False).replace('{',r'\x7b')+');\n'
wrap={'vladx':vladx}
labels={'vladx':['VladX','vladx-core / QuickJS']}
def register(reg):
 reg('vladx','qjs',['--std','--script','/tools/teamjsmineuzd-vladx.js'],[('пусть x = 6; печать(x*7);','42\n'),('функция sq(x){вернуть x*x;} печать(sq(8));','64\n')],'github.com/vladx-official/vladx-core/tree/2f7e7be87972e10281696f783ae42af045f01818')
