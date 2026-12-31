import json
from urllib.parse import quote
D='__INSERT_TABLE__'
class Program(str):pass
def trit(n):
 return ''.join('abc'[n//k%3] for k in (9,3,1))
def push(n):
 return 'aaa'+trit(n%26)+(trit(n//26) if n>=26 else '')+'ccc'
def sh(n):
 if n<10:return str(n)
 # Arithmetic is FIFO. Each pair reduces to one number before the next operand.
 if n<81:
  x=int(n**.5)
  return str(x)+str(x)+'*' + (sh(n-x*x)+'+' if n!=x*x and n-x*x<10 else ('9+%s+'%(n-x*x-9) if n!=x*x else ''))
 return '99*'+('9+'*((n-81)//9))+str((n-81)%9)+'+'
def cell(n):
 # Choose zero or copy the nearest precomputed constant and adjust.
 start,c=min(((0,'!a'),(48,'>ca'),(98,'>da')),key=lambda z:abs(z[0]-n))
 return c+('a' if n>=start else 'A')*abs(n-start)+',a'
enc={'abclang33':lambda n:push(n)+'cab','shishe33':lambda n:sh(n)+'v','memleek33':lambda n:'?%d;'%n,'pmmn33':lambda n:'inc_by(0,%d);output(0);'%(n+1),'esoasm33':lambda n:'SET $1 %d\nOUTPUT $1\n'%n,'fourcell33':cell}
lists={k:[f(n) for n in range(256 if k=="shishe33" else 128)] for k,f in enc.items()}
def table(d,k):
 return d.translate(dict(enumerate(lists[k])))
def build(s,k):
 if k=='shishe33':s=s.encode().decode('latin1')
 else:assert s.isascii()
 t=Program(('bbbbbb(b{cccccccc}+ccd dd' if k=='fourcell33' else '')+D.join(table(v,k) for v in s.split(D))+'\n');t.raw=s;t.k=k
 return t
wrap={k:lambda s,k=k:build(s,k) for k in enc}
def host(p):
 s=p.raw;k=p.k
 a=json.dumps(lists[k],separators=(',',':'))
 if k=='abclang33':
  from teamjsha import nodeon
  q=nodeon(s+'\n')[6:-3]
  return "fn f(c){return "+a.replace(chr(34),chr(39))+"[c.charCodeAt(0)]} print("+q+".split('').map(f).join('')) \n"
 if k=='memleek33':
  from teamjsga import lume
  q=lume(s+'\n')[5:-1]
  return 'to f(c) -> "?"+c.charCodeAt(0)+";"\nshow '+q+'.split("").map(f).join("")\n'
 if k=='pmmn33':
  from teamjsminempl import orienteddirect
  q=orienteddirect(s)[5:-3]
  return '@log(('+q+'+"\\n").split("").map(c=>"inc_by(0,"+(c.charCodeAt(0)+1)+");output(0);").join(""));\n'
 if k=='esoasm33':
  from teamrustno import cookie
  q=cookie(s+'\n')[9:-3]
  return "sprinkle("+q+r".split('').map(c=>'SET $1 '+c.charCodeAt(0)+'\nOUTPUT $1\n').join(''));"+"\n"
 if k=='shishe33':
  a=a.replace(chr(34),chr(96))
  from teamrustnc import bangla
  import re
  chunks=re.findall(r'[\x80-\xff]+|[\x00-\x7f]+',s[:-1])
  t='+'.join(bangla(chunk+'\n')[11:-3] if chunk.isascii() else 'String.fromCharCode('+','.join(str(ord(c)) for c in chunk)+')' for chunk in chunks)+'+String.fromCharCode(10)'
  return "const codes="+a+";const chars="+t+";print_koro(chars.split(String()).map(c=>codes[c.charCodeAt(0)]).join(String()));\n"
 if k=='fourcell33':
  from teamjsbb import single
  a="'"+'|'.join(lists[k])+"'.split('|')"
  return "buek codes = "+a+" karojo f(x){ jadi codes.slice(x.charCodeAt(0),x.charCodeAt(0)+1).join('') } cetak 'bbbbbb(b{cccccccc}+ccd dd' + "+single(s+'\n')+".split('').map(f).join('')\n"
parents={'lumelang':'memleek33','orienteddirect':'pmmn33','nodeon':'abclang33','cookie':'esoasm33','bangla':'shishe33','minang':'fourcell33'}
records={
'fourcell33':('4cell',101762,'four cells, arithmetic, copies and counted loops',[
 ('aabb+abd.d','4'),('aaa(a{bb}.b','6'),('aaaa>abA-abc.c!b.b','-10')],'+azb'),
'shishe33':('Shishe+',205961,'FIFO arithmetic with a secondary stack',[
 ('67*^','42'),('34r-^','-1'),('7pP^','7')],'v'),
'abclang33':('ABCLang',196921,'base-26 stack, register and arithmetic',[
 (push(6)+push(7)+'babcaa','42'),(push(65)+'bcabbccab','A'),(push(5)+push(2)+'baacaa','3')],'cab'),
'esoasm33':('Esoasm',112207,'assembly registers, immediate operations and character output',[
 ('SET $1 60\nADD $1 5\nOUTPUT $1','A'),('SET $1 22\nSET $2 3\nMUL $1 $2\nOUTPUT $1','B'),('SET $1 75\nSET $2 $1\nSUB $2 8\nOUTPUT $2','C')],'OUTPUT $7'),
'memleek33':('MEMORYLEEK',149125,'eager value memory and mutable pointers',[
 ('point x;x = 6 * 7;!x','42'),('point x;x = 66;x ~~ 65;?x','A'),('point y;value 12;y ~> -1;!y;!y + 1','1213')],'!missing'),
'pmmn33':('Portable Minsky Machine Notation',133169,'counter control flow, RLE and output extensions',[
 ('inc_by(0,66);output(0);output(0);','A'),
 ('inc_by(1,3);inc_by(2,64);while(dec(1)){inc(2);}output(2);','B'),
 ('if(dec(1)){inc(2);}else{inc_by(2,68);}output(2);','C')],'inc(-1);')}
labels={k:[v[0],v[0]+' '+v[2]+' subset / QuickJS WASI'] for k,v in records.items()}
def register(reg):
 for k,(name,old,_,tests,bad) in records.items():
  ref='esolangs.org/w/index.php?title='+quote(name.replace(' ','_'))+'&oldid='+str(old)
  reg(k,'qjs',['--std','--script','/tools/ivy50633a/main.js',k],tests,ref)
