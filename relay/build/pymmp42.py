import json
def michiscript(s):
 assert s.endswith('\n')
 return 'traer '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'michiscript':michiscript}
labels={'michiscript':['MichiScript','MininoSua/My-own-programming-language-MichiScript']}
def register(reg):
 reg('michiscript','python',['-B','/tools/pymmp42/mrun.py'],[('x = 6\ntraer x * 7\n','42\n'),('si 3 > 2 {\n traer "si"\n}\n','si\n'),(michiscript('a"b\\n\n'),'a"b\\n\n')],'github.com/'+labels['michiscript'][1])
