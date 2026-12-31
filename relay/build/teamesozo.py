import re
def qolang(s):
 assert s.endswith('\n')
 parts=[]
 for x in re.split(r'''(["'])''',s[:-1]):
  if x:parts.append('chr('+str(ord(x))+')' if x in ('"',"'") else "'"+x+"'")
 return 'println('+' + '.join(parts)+'); \n' 
wrap={'qolang':qolang}
labels={'qolang':['QoLang','QoLang/QoLang']}
def register(reg):
 reg('qolang','python',['-B','/tools/teamesozo/main.py'],[('println(6 * 7);','42\n'),("println('a' + chr(34) + 'b');",'a"b\n'),(qolang('abc\n'),'abc\n')],'github.com/QoLang/QoLang/tree/82ab533fe42d284b04b0b6d8a6eec147876b7340')
