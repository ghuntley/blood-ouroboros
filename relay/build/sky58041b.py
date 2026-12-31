import json
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
digits='GHIJKLMNOPQRSTUVWYZ'
def enc(n):return (enc(n//19) if n>=19 else '')+digits[n%19]
def table(d,k):return '+h\n'.join(d)+'+h\n'
def nlg(s):
 assert s.isascii()
 lines=['']*700
 lines[0]='\\,H'
 for i in range(1,18):lines[i]=enc(i)+'+H,'+enc(i+1)
 lines[18]='Z+HG';lines[19]=',G'
 i=37
 for ch,n in [('h',256)]+[(c,256+ord(c)) for c in alpha]+[('r',700)]:
  lines[i]=enc(n)+','+ch;i=n
 for c in range(128):lines[512+c]='G:'+enc(256)+'*G+r+H,r'
 m={i:enc(i+512)+'\n' for i in range(128)}
 return '\n'.join(lines)+'\n'+D.join(t.translate(m) for t in s.split(D))+'\n'
def groq(s):
 a,b=s.split(D)
 def lit(t):return "'"+t.replace('\\','\\\\').replace('\n','\\n')+"'"
 def compact(body):
  subs=[]
  for marker,count in zip('!@#',(16,4,1)):
   token=(enc(512+92)+'\n')*count
   if body.count(token)>20:
    body=body.replace(token,marker);subs.append((marker,token))
  value=lit(body)
  for marker,token in subs:
   value='array::join(string::split('+value+','+lit(marker)+'),'+lit(token)+')'
  return value
 return compact(a)+" + array::join(string::split('"+D+"',''),'+h\\n') + "+compact('+h\n'+b)+"\n"
def install(w):w['groq']=groq
wrap={'nlg58041':nlg}
labels={'nlg58041':['No Literals, Gotos Only, Final Destination!','Base-19 variable concatenation and line-address output / CPython WASI']}
def arithmetic(op,dst):
 lines=['']*257
 lines[0]='\\,a';lines[1]='a+a,b';lines[2]='b*b,c';lines[4]='c*c,p'
 lines[16]='p*p,m';lines[256]=op
 lines[dst]=':m+b'
 return '\n'.join(lines)+'\n'
controls={'nlg58041':[(arithmetic('p*c+a',65),'A'),(arithmetic('p*c-p',48),'0'),(nlg('x\ny'),'x\ny')]}
bad={'nlg58041':'\\,a+b\n\n'}
def register(reg):reg('nlg58041','python',['-B','/tools/sky58041b/nlg.py','nlg58041'],controls['nlg58041'],'github.com/SomethingFawful/nlgofd/tree/faed8adc7c42a2b2a20fc1a5b7905b17cdb13873')
