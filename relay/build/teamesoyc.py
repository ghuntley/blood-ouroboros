import json
def nolout(s):
 assert s.endswith('\n')
 return 'nolout('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'nolout':nolout}
labels={'nolout':['Nolang','FNBBDevs/nolang']}
def register(reg):
 reg('nolout','python',['-B','/tools/teamesoyc/main.py'],[('nolout(6 * 7)\n','42\n'),('nolout("ab"+"cd")\n','abcd\n'),(nolout('a"b\\\n'),'a"b\\\n')],'github.com/FNBBDevs/nolang/tree/e5d14bc78010a541a1f03146001dc162c9b07401')
