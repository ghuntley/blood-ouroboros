import re,json
def door(t):
 assert t.isascii() and '\0' not in t
 out=[]; start=10
 for i,q in enumerate(re.findall('[^"\n\r]+|["\n\r]',t)):
  if len(q)==1:
   out.append('~give %'+str(ord(q))+' to 1 also at 1 join 1 and %1')
  else:
   size=len(q)+(33554432 if '__INSERT_TABLE__' in q else 0)
   out.append(f'~group g{i} from %{start} to %{start+size-1} also affect g{i} into "{q}"')
   out.append(f'~each g{i} into 0 task choose full 0 give 0 to 1 also at 1 join 1 and %1')
   start+=size
 return '\n'.join(out)+'\n~publish\n'
def plist(t):
 assert t.isascii()
 return '$MMA$\n'+''.join('Print<['+str(ord(x))+']\n' if len(x)==1 else 'Print<"'+x+'"\n' for x in re.findall('[^"\n\r]+|["\n\r]',t))
def bhv(t):
 assert t.endswith('\n')
 return '@'+'+'.join(('"'+x+'"' if "'" in x else "'"+x+"'") for x in re.findall("[^']+|'+",t[:-1]))+'\n'
def imp(t):
 return '%begin\nprint string('+'.'.join('to string(nl)' if a=='\n' else '"'+a.replace('"','""')+'"' for a in re.findall('[^\n]+|\n',t))+')\n%end %of %program\n'
def sim(t):
 return 'function main()\nend function "'+t.replace('"','""').replace('{','{7b}').replace('\n','{a}')+'"\n'
def uni(t):
 return 'ā('+json.dumps(t)+');\n'
wrap={'doorspace':door,'powerlist':plist,'behaviour49':bhv,'imp77':imp,'simpol':sim,'unicodinido':uni}
data={
 'doorspace':('Doorspace','Transient arrays, arithmetic, contiguous groups and conditional iteration','esolangs.org/w/index.php?title=Doorspace&oldid=96980',[
 ('~at 0 join %31 and %34 also give 0 to %0 also publish','A'),
 ('~group word from %2 to %4 also affect word into "cat"\n~each word into 0 task give 0 to 1 also at 1 join 1 and %1\n~publish','cat'),
 ('~make 3 into %67 also choose full 3 give 3 to %0\n~publish','C'),
 (door('a"b\n'), 'a"b\n')],'~publishx'),
 'powerlist':('Powerlist','ASCII list manipulation, pop, clone, length, display and print','esolangs.org/w/index.php?title=Powerlist&oldid=80487',[
 ('$MMA$\n~L~\nL<"abc"\nDisplay<L?','3'),
 ('$MMA$\n~L~\nL<[65;66]\n:L\nPrint< <+L','AAB'),
 ('$MMA$\n~A~\nA<"ho"\nPrint<A>','o'),
 (plist('Q"\n'),'Q"\n')],'$MMA$\nPrint<Unknown>'),
 'behaviour49':('Behaviour','Print, assignments, scalar and string expressions','github.com/FabricioLince/BehaviourEsolang',[
 ('@6*7','42\n'),('a = "cat";@a*2','catcat\n'),('s="fine";@s-"i"','fne\n'),(bhv('one\ntwo\n'),'one\ntwo\n')],'@nope'),
 'imp77':('Imp77','Integer assignments, guarded statements and string concatenation','rosettacode.org/wiki/Towers_of_Hanoi#Imp77',[
 ('%begin\n%integer n = 5\nprint string("sum ".itos(n+7,0))\n%end %of %program','sum 12'),
 ('%begin\nprint string("yes") %if 5 >= 3\nprint string("no") %if 2 >= 6\n%end %of %program','yes'),
 (imp('a"b\nxyz'), 'a"b\nxyz')],'%begin\nprint string(nope)\n%end %of %program'),
 'simpol':('SIMPOL','Main functions, declarations, conditional expressions and return strings','rosettacode.org/wiki/Hello_world/Text#SIMPOL',[
 ('function main()\ninteger n\nn = 2 + 3\nend function .if(n == 5, "ok", "bad")','ok'),
 ('function main()\nstring s\ns = "ha"\nend function s + s','haha'),
 ('function main()\nend function .if(1 == 3, "a", "b")','b'),
 (sim('a"b\n'), 'a"b\n')],'function main()\nend function x'),
 'unicodinido':('Unicodinido','Cyrillic variable types, expressions and Latin extended IO','esolangs.org/w/index.php?title=Unicodinido&oldid=184291',[
 ('А x = 6; ī(x × 7);','42'),('В s = "hi"; ā(s + "!");','hi!'),('А a = 6; a = a + 3; ī(a);','9'),
 (uni('ab\n"cd"'),'ab\n"cd"')],'ā(oops);')}
labels={k:[v[0],v[1]+' subset / CPython WASI'] for k,v in data.items()}
def register(reg):
 for k,(name,desc,ref,tests,neg) in data.items():
  reg(k,'python',['-B','/tools/spire48649a.py',k],tests,ref)
