import json,string
D='__INSERT_TABLE__'
def cell(n):
 if n<10:return '6'+str(n)
 return cell(n//2)+'B$'+('4' if n%2 else '')
codes={n:cell(n)+'9' for n in range(128)}
def encode(s):
 assert s.isascii()
 return s.translate(codes)
class Program(str):pass
def celsee(s):
 result=Program(D.join(map(encode,s.split(D))))
 result.plain=s
 return result
def oot(s):
 raw=s.plain
 safe=string.ascii_letters+string.digits+'_'
 table={c:c for c in safe}
 alphabet=iter("!$%&'()*+,-./;?[]^|"+''.join(chr(i) for i in range(161,255)))
 for c in sorted(set(raw)-set(safe),key=lambda x:(x!=chr(92),x)):table[c]=next(alphabet)
 rules=['~'+v+'::='+codes[ord(k)]+'~' for k,v in table.items()]
 return 'import stdio\n'+'\n'.join(rules)+'\n~>::=\n@::={TextOutput}\n\n@~'+raw.translate(str.maketrans(table))+'>'
loop=';(2)>($)>xPut(2,1)1+<(1)>(2,1)=(?)(,0)_1?:'
def mimsy(s):
 assert '"' not in s and '\r' not in s
 return '(2)2,'+'10xPut'.join(('"'+line+'"(0)<(1)$<(2,1)0<'+loop) if line else '' for line in s.split('\n'))
def o42(s):
 return 'Use namespace \'Console\'\n@Main (\n Print '+json.dumps(s,ensure_ascii=False)+'\n)'
def lor(s):
 return '.|->. out!<-'+json.dumps(s)+' .->|.\n'
def emot(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return '(•o•) '+s[:-1]
wrap=dict(emoticon03=emot,loreran03=lor,o42a03=o42,mimsy03=mimsy,oot03=oot,celsee03=celsee)
wiki='esolangs.org/w/index.php?title='
spec={
'emoticon03':('Expression',wiki+'Expression&oldid=199590','Emoticon branches and bindings',[('(•o•) "Hi"','Hi\n'),(':# a = 2\n=/ a = 2\n(•o•) equal\n=O','equal\n'),(':# x = :(\n=/ x = :)\n(•o•) no\n=|\n(•o•) yes\n=O','yes\n')]),
'loreran03':("Lo'reran",wiki+'Lo%27reran&oldid=101784','Actions, integer updates and output',[(lor('ok'),'ok'),('.|->. n![[int]]10 n!n-3 out!<-n .->|.','7'),('.|->. out!<-("Hi"!<-crlf) .->|.','Hi\r\n')]),
'o42a03':('o42a','github.com/o42a/o42a/tree/d2d163b75ab74ff0c4233609f8e3403caebcf895','Main, Console printing and expressions',[(o42('Hi'),'Hi'),(o42('X').replace('"X"','[6 * 7]'),'42'),(o42('X').replace('"X"','"A" [2 + 3] nl'),'A5\n')]),
'mimsy03':('Mimsy',wiki+'Mimsy&oldid=20096','Hand, selection, arrays, flags and branches',[('65xPut','A'),('(0)8<8*<1+ xPut','A'),(mimsy('abc'),'abc'),('(0)60<;(0)1+<xPut63=(?)(,0)_1?:','=>?')]),
'oot03':('Object oriented Thue',wiki+'Object_oriented_Thue&oldid=112041','Rewriting and stdio objects',[('import stdio\n{TextOutput}Hi','Hi'),('import stdio\nAB::=C\nC::={TextOutput}42\n\nAB','42'),('import stdio\n~a::=X~\n~>::=\n@::={TextOutput}\n\n@~aaa>','XXX'),('import stdio\n{HexOutput}\\U0041','A')]),
'celsee03':('CelseeLang',wiki+'CelseeLang&oldid=91520','ENV and control flow',[('67$','7'),('6947','10'),('68B$B$B$49','A'),('394874107','0123456789')])}
labels={k:[n,d+' subset / '+('C WASI' if k in ('celsee03','mimsy03') else 'CPython WASI')] for k,(n,u,d,t) in spec.items()}
def register(reg):
 for k,(n,u,d,t) in spec.items():
  if k=='celsee03':reg(k,'ivy50603a',[],t,u)
  elif k=='mimsy03':reg(k,'ivy50603a_mimsy',[],t,u)
  else:reg(k,'python',['-B','/tools/ivy50603a.py',k],t,u)
