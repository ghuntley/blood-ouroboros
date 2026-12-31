from goteaml import line
def rolang(s):
 assert '"' not in s
 return 'io.println("'+line(s)+'");\n'
wrap={'rolang':rolang}
labels={'rolang':['RoLang','RougherO/RoLang']}
def register(reg):
 reg('rolang','goteamhxrolang',[],[('io.println(6*7);','42\n'),('let x = 10; io.println(x+5);','15\n'),(rolang('a\nb\n'),'a\nb\n')],'github.com/RougherO/RoLang')
import re
def victoria(s):
 assert s.isascii()
 parts=['chr('+str(ord(x))+')' if len(x)==1 and x in '"\x60\\$\n\r\t' else chr(96)+x+chr(96) for x in re.split('(["\x60\\\\$\\n\\r\\t])',line(s)) if x]
 while len(parts)>1:parts=['('+parts[i]+'+'+parts[i+1]+')' if i+1<len(parts) else parts[i] for i in range(0,len(parts),2)]
 return 'print('+parts[0]+')\n'
