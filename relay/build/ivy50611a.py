import json
D='__INSERT_TABLE__'
class Program(str):pass
def table(s,k):
 f={
  'matag11':lambda i:f'{i},',
  'action11':lambda i:f'{i},write,',
  'bwtfn11':lambda i:f'add {i}\n',
  'ndsc11':lambda i:f'1 {i}\n',
  'ewpl11':lambda i:'_'+'~'*(i//10)+'+'*(i%10)+'>',
  'mindw11':lambda i:"'"+']'*(i//10)+'+'*(i%10)+'.',
 }[k]
 return s.translate({i:f(i) for i in (set(range(128)) | set(map(ord,s)))})
plans=[
 ('arrows','matag11','orc','[[',']]\n\n>\n'),
 ('kaffeine','action11','pakhi','','halt\n'),
 ('yoptascript','bwtfn11','sslmilcsu','open a\n','close a\nout a\n'),
 ('lollang','ndsc11','quicktypepl','','12\n'),
 ('sanskriti','ewpl11','ekush','',''),
 ('taiga','mindw11','frogmini','','\n')]
def source(k,start,end,s):
 assert s.isascii() or k=="action11"
 text=D.join(table(t,k) for t in s.split(D))
 if k=='matag11':text=text[:-1]
 p=Program(start+text+end);p.payload=s
 return p
def emit(host,k,start,end,p):
 s=p.payload
 import teamjsgx,teamjsgt,teamjsmineo,teamjsmineuzq
 import goteamngx,teamjsiljm
 if host=='arrows':x=goteamngx.arrows(s+'\n')
 if host=='kaffeine':x=teamjsiljm.kaffeine(s+'\n')
 if host=='yoptascript':x=teamjsmineuzq.yoptascript(s+'\n')
 if host=='lollang':x=teamjsgt.lollang(s).replace(chr(39)+');',chr(92)+'n'+chr(39)+');')
 if host=='sanskriti':x=teamjsgx.sanskriti(s)
 if host=='taiga':x=teamjsmineo.taiga(s+'\n')
 a,b={'arrows':(7,1),'kaffeine':(12,1),'yoptascript':(x.find('(')+1,len(') нахуй\n')),'lollang':(len("haha emit(x){xd(x);}emit("),3),'sanskriti':(9,2),'taiga':(3,1)}[host]
 lit=x[a:len(x)-b]
 def q(t):return "'"+t.replace("'","\\x27").replace('\n','\\n')+"'"
 f={'matag11':"n+','",'action11':"n+',write,'",'bwtfn11':"'add '+n+'\\n'",'ndsc11':"'1 '+n+'\\n'",'ewpl11':"'_'+'~'.repeat(Math.floor(n/10))+'+'.repeat(n%10)+'>'",'mindw11':"String.fromCharCode(39)+']'.repeat(Math.floor(n/10))+'+'.repeat(n%10)+'.'"}[k]
 expr=lit+".replace(/[^]/g,function(c){var n=c.charCodeAt(0);return "+f+"})"
 if host in ("taiga","sanskriti"):expr=expr.replace("var n=c.charCodeAt(0);","").replace("n/10","c.charCodeAt(0)/10").replace("n%10","c.charCodeAt(0)%10")
 if k=='matag11':expr+='.slice(0,-1)'
 if host in ('lollang','yoptascript','taiga','arrows','kaffeine'):end=end[:-1]
 return x[:a]+q(start)+'+'+expr+'+'+q(end)+x[len(x)-b:]
from functools import partial
wrap={k:partial(source,k,start,end) for h,k,t,start,end in plans}
hosts={h:partial(emit,h,k,start,end) for h,k,t,start,end in plans}
specs={
 'matag11':('Matag','Byte matrix FIFO, arithmetic, rotation and output',130356,[('[[32]]\n[[33]]\n\n+>','A'),('[[65,66]]\n\n:>>','ABAB'),('[[65]]\n[[66]]\n\n/>>','BA')],'[[256]]\n\n>'),
 'action11':('ActionLang','Row stack, arithmetic, duplication and return values',190734,[('6,7,multiply,output','42'),('65,duplicate,write,write','AA'),('7,discard,left,output','7')],'1,bogus'),
 'bwtfn11':('BWTFN','Named buffers and cardinality',90902,[('open a\nadd 65*3\nclose a\nout a','AAA'),('open b\nadd 66\nclose b\noutput b*2','B\nB\n'),('open a\nadd 43\nclose a\nopen b\nadd 45\nclose b\nout b\nout a','-+')],'out a'),
 'ndsc11':('Nondescript','Byte stack, arithmetic, labels, jumps and print',89422,[('4 255\n5\n0','0'),('4 65\n10\n5\n2\n3\n2','BA'),('4 0\n8 1\n1 65\n6 1\n1 66','B')],'27'),
 'ewpl11':('Ewpl','Single accumulator, decimal and character output',85195,[('~~~~~~+++++>+>','AB'),('~~=-/','9'),('~+_++\\','2\n')],'?'),
 'mindw11':('Mindwhipper','Tape arithmetic and character output',102710,[(']]]]]]+++++.','A'),(']>++<;>;','102'),("]]['++;/",'2\n')],'?')}
labels={k:[n,t+' / CPython WASI'] for k,(n,t,*_) in specs.items()}
def register(reg):
 for k,(name,desc,revision,tests,bad) in specs.items():
  reg(k,'python',['-B','/tools/ivy50611a/main.py',k],tests,'esolangs.org/w/index.php?title='+name+'&oldid='+str(revision))
