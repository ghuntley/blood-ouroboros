def marsik(s):
 assert s.endswith('\n')
 t=s[:-1]
 chars='"\'\\\n\r'
 for c in chars:
  mark='ZZch'+str(ord(c))+'ZZ'
  assert mark not in s
  t=t.replace(c,mark)
 exp="'"+t+"'"
 for c in chars:
  mark='ZZch'+str(ord(c))+'ZZ'
  if mark in t:
   exp="string.gsub("+exp+",'"+mark+"',string.char("+str(ord(c))+"),99999999)"
 return 'source = '+exp+'; print(source)\n'
def vasm(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1] and '\r' not in s
 return 'createvalue source "'+s[:-1]+'"\nmovetosector ax source\nrunsectors\n'
wrap={'vasmdan':vasm,'marsik':marsik}
labels={'vasmdan':['VAsm','DanXvoIsMe/VAsm'],'marsik':['Marsik','hh2734/Marsik']}
def register(reg):
 for n,a,b,c in [
 ('vasmdan',('createvalue n 6\nadd n 36 m\nmovetosector ax m\nrunsectors\n','42\n'),('createvalue x a\nmove x y\nmovetosector ax y\nrunsectors','a\n'),'a b\n'),
 ('marsik',('var = 6; print(var*7)','42\n'),("print(string.upper('test'))",'TEST\n'),'a "b"\\c\n\'d\n')]:
  reg(n,'lua',['/tools/teamluax/'+n+'.lua'],[a,b,(wrap[n](c),c)],'github.com/'+labels[n][1])
