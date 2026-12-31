import re
def kavuntr(s):
 assert s.endswith('\n')
 assert '\n' not in s[:-1]
 parts=[]
 for x in re.split(r'''(["'=])''',s[:-1]):
  if x:parts.append('chr('+str(ord(x))+')' if x in ('"',"'",'=') else "'"+x+"'")
 while len(parts)>1:
  parts=['('+' + '.join(parts[i:i+2])+')' for i in range(0,len(parts),2)]
 return parts[0]+' yaz\n' 
wrap={'kavuntr':kavuntr}
labels={'kavuntr':['Kavun (DemieroX)','DemieroX/kavun']}
def register(reg):
 reg('kavuntr','python',['-B','/tools/teamesozv/main.py'],[('6 * 7 yaz','42\n'),('x eşittir 39\nx + 3 yaz','42\n'),(kavuntr('a"b\n'),'a"b\n')],'github.com/DemieroX/kavun/tree/963cafa8fa2f131e4b40549c371fb69f8f6e5c16')
