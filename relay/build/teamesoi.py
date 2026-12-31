import json
def drib(s):
 assert s.endswith('\n')
 escaped=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22')
 return 'val text = "'+escaped+'";println(text);\n'
def gotolang(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s
 return 'OUTPUT "'+s[:-1]+'";\n'
wrap={'gotolang':gotolang,'drib':drib}
labels={'gotolang':['gotoLang','aDotInTheVoid/gotoLang'],'drib':['Drib','drib-lang/adi']}
def register(reg):
 for name,tests,pin in [('drib',[('println(mul("6","7"));','42\n'),('val a = "5";println(add(a,"9"));','14\n'),(drib('A\\b"Hi"\n'),'A\\b"Hi"\n')],'cca8da598a7ad90e4c2c58ea9a10f1df9ebfc5c5'),
 ('gotolang',[('OUTPUT 6 * 7;','42\n'),('GOTO 2; OUTPUT "bad"; OUTPUT "jump";','jump\n'),(gotolang('a\\n\n'),'a\\n\n')],'5ad30e99f76b9d206a51009a98ebd91a8ab3b663')]:
  reg(name,'python',['-B','/tools/teamesoi/'+name+'/main.py'],tests,'github.com/'+labels[name][1]+'/tree/'+pin)
def yaoyan(s):
 assert s.endswith('\n') and '」' not in s
 return '定 引 为 以 三十四 问 取字 。言 「'+s[:-1].replace('"','」 加 引 加 「')+'」 。\n'
wrap['yaoyan']=yaoyan
