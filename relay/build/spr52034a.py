import json
D='__INSERT_TABLE__'
class Program(str):pass
def code(s,src):
 t=Program(s);t.payload=getattr(src,'payload',src);return t
cells=list(dict.fromkeys(map(ord,'\\~20J9dKx3abcdefX0123456789')))
cells.extend(i for i in range(128) if i not in cells)
init='m'.join('I'*(i//5)+'i'*(i%5) for i in cells)
mcmd={x:'!'+(str(i) if i else '') for i,x in enumerate(cells)}
def mbody(s):return s.translate(mcmd)
def mox(s):
 assert s.isascii()
 return code(init+D.join(mbody(p) for p in s.split(D)),s)
registers='!0123456789iIm'
ocmd={ord(x):'p%x;'%j for j,x in enumerate(registers)}
oinit=''.join('%x=%d;'%(j,ord(x)) for j,x in enumerate(registers))
def obody(s):return s.translate(ocmd)
def owk(s):
 assert not set(s)-set(registers+D)
 return code(oinit+D.join(obody(x) for x in s.split(D))+'\n',s)
def cirprog(body):return 'pragma circom 2.1.0;\ntemplate Trace() {\n'+body+'\n}\ncomponent main = Trace();\n'
def circom(s):
 assert s.endswith('\n') and '"' not in s and '\\' not in s
 return code(cirprog('log("'+s[:-1].replace('\n','");\nlog("')+'");'),s)
def evaldraw(s):
 assert '%' not in s
 return code('() { printf('+json.dumps(s)+'); }\n',s)
def charcsv(s):return ','.join(map(str,map(ord,s)))
def recdata(s):return s.translate({i:'c%d,'%i for i in range(128)})
def recurl(s):
 raw=s.payload
 pos=s.index(oinit)+len(oinit)+len(obody(init))
 end=s.index(chr(92),pos)
 assert s[pos:end]==D.join(obody(mbody(x)) for x in raw.split(D))
 hdr=''.join('c%d:<%s>;'%(i,charcsv(obody(mcmd[i]))) for i in range(128))
 hdr+='left:<'+charcsv(s[:pos])+'>;right:<'+charcsv(s[end:])+'>;A:<left,'
 tail='right>;A$0;'
 txt=Program(hdr+D.join(recdata(x) for x in raw.split(D))+tail)
 txt.fields=hdr,raw,tail
 return txt
def lit(x):return json.dumps(x).replace('{','\\{')
def cxprog(body):return 'void main() {\n'+body+'\n}\n'
def cx(s):
 a,b,c=s.fields
 body='print("c"); print(int(text[i])); print(",");'
 for ch in '#@~^!':
  if ch not in b:
   b=b.replace(chr(92),ch)
   body="if (text[i] == '"+ch+"') { print(\"c92,\"); } else { "+body+" }"
   break
 return cxprog('var text = '+lit(b)+';\nprint('+lit(a)+');\nfor i in 0..text.size() { '+body+' }\nprint('+lit(c)+');')
wrap={'moxxo34':mox,'owk34':owk,'circom34':circom,'evaldraw34':evaldraw,'recurl34':recurl,'cx34':cx}
def table(s,name):
 if name=='cx34':return s
 if name=='recurl34':return recdata(s)
 if name=='moxxo34':return mbody(s)
 return obody(mbody(s))
info={
'moxxo34':('Moxxoxo','Memory shifts, updates, conditional jumps, addressed output','esolangs.org/w/index.php?title=Moxxoxo&oldid=200557',[('Iii~0','7'),('IImio~0','9'),('IIIIIIIIIIIII!','A'),('i\ng1,3\n~0','4')],'?'),
'owk34':('Owk','Byte register arithmetic, character loads and output','esolangs.org/w/index.php?title=Owk&oldid=78035',[("a='Z';pa;",'Z'),('a=60;1=6;b<a+1;pb;','B'),('1=8;2=8;f<1*2;pf;pf;','@@')],'z=0;'),
'circom34':('Circom','Constant templates, local expressions and witness log reports','github.com/iden3/circom/tree/9b4b23331644e17868c90a85768826ed3bcba59f',[(cirprog('log("hi");'),'hi\n'),(cirprog('var n = 6 * 7;\nlog(n);'),'42\n'),(cirprog('log("total",2+3);'),'total 5\n')],cirprog('log(z);')),
'evaldraw34':('Evaldraw','One-frame numeric expressions and captured printf text','advsys.net/ken/evaldraw.zip',[(evaldraw('hi\n'),'hi\n'),('() { a=5; printf("%g",a*8); }','40'),('() { printf("%.2f",6+7); }','13.00')],'() { printf("%g",missing); }')}
info.update({
'recurl34':('Recurl','List references, append, arithmetic, indexed writes and ASCII output','esolangs.org/w/index.php?title=Recurl&oldid=97001',[('A:<60,32>+<5,2>;A$0;','A"'),('L:<66>;L[<65>;L]<67>;L$-2;','BC'),('A:<1,2>;B:<A,A>;B+1<3>;B#2;','42')],'A:<absent>;A$0;'),
'cx34':('cx','String bindings, iteration, integer conversions and console output','github.com/cx-language/cx/tree/381824fd3746783db1051facc057756bbea9adca',[(cxprog('println("Hello world");'),'Hello world\n'),(cxprog('var x = 6;\nprintln(x*7);'),'42\n'),(cxprog('var t = "ab";\nfor j in 0..t.size() { print("<"); print(int(t[j])); print(">"); }'),'<97><98>')],cxprog('print(missing);'))})
labels={k:[v[0],v[1]+' / CPython WASI'] for k,v in info.items()}
def register(reg):
 for k,(_,_,ref,tests,_) in info.items():reg(k,'python',['-B','/tools/spr52034a/run.py',k],tests,ref)
