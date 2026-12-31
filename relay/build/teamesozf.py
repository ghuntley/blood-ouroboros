import json
def foxl(s):
 assert s.endswith('\n')
 return 'write('+json.dumps(s[:-1])+');\n'
wrap={'foxl':foxl}
labels={'foxl':['FoxL','FoxH2010/FoxL']}
def register(reg):
 reg('foxl','python',['-B','/tools/teamesozf/main.py'],[('write(6 * 7);','42\n'),('let x = 39; write(x + 3);','42\n'),(foxl('abc"123\n'),'abc"123\n')],'github.com/FoxH2010/FoxL/tree/9f9890329fabdb97046eff45c8b40965c25d6036')
