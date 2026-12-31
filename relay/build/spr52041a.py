import json
D='__INSERT_TABLE__'
class Program(str):pass
def routine(n):
 s='def b'+str(n)+'\npush\n'
 for i in range(8):
  if n&(1<<i):s+='flip\n'
  if i<7:s+='next\n'
 return s+'out\n'+'prev\n'*7+'pop\nret\n'
pre=''.join(map(routine,range(128)))+'def main\n'
sides={'mtz41','gpx41','chp41'}
def table(s,k):
 if k=='mtz41':return mtzbytes(table(s,'gpx41'))
 return s.translate({n:('run b%d\n'%n if k=='chp41' else str(n)+'p') for n in range(128)})
def mtzbytes(s):return s.translate({n:str(n)+'&'+'>'*len(str(n)) for n in range(128)})
def emit(k,s):
 assert s.isascii()
 x=Program((pre if k=='chp41' else '')+D.join((mtzbytes(t) if k=='mtz41' else table(t,k)) for t in s.split(D))+('halt\n' if k=='chp41' else ''))
 x.orig=s
 return x
def cnis(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return '[initial]\na0\n[rules]\na0 > b+\n[translation]\na >\nb > '+s
def bsml(s):
 return 'open Bsml\nlet data = mkpar (fun pid -> '+json.dumps(s.orig)+')\nlet () = print_string '+json.dumps(pre)+'; String.iter (fun c -> Printf.printf "run b%d\\n" (Char.code c)) (proj data 0); print_string "halt\\n"\n'
def cstar(s):
 data=json.dumps(s.orig.orig)
 codes=','.join(json.dumps(table(chr(n),'mtz41')) for n in range(128))
 return 'shape [2] Lane; int:Lane offset; char *text='+data.replace("%",chr(92)+"045")+'; char *words[]={'+codes+'}; main(){ int i; with(Lane){offset=0;} for(i=0;text[i];i++){printf("%s",words[text[i]+[0]offset]);} }\n'.replace("%",chr(92)+"045")
wrap={k:(lambda s,k=k:emit(k,s)) for k in sides}
wrap.update(csta41=cstar,cnis41=cnis,bsml41=bsml)
hosts={}
meta={
'cnis41':('1cnis','Single synchronous rewrite and translation','esolangs.org/w/index.php?title=1cnis&oldid=31189'),
'mtz41':('MoreThanZero','Decimal character stack interpreter','esolangs.org/w/index.php?title=MoreThanZero&oldid=192899'),
'gpx41':('GPRX 3000','Unsigned register CPU and output port','esolangs.org/w/index.php?title=GPRX_3000&oldid=54161'),
'chp41':('Chomp','Bit cursor, byte stack and subroutines','esolangs.org/w/index.php?title=Chomp&oldid=191508'),
'csta41':('C*','Thinking Machines parallel shapes and indexed scalar printing','people.csail.mit.edu/bradley/cm5docs/CStarProgrammingGuide.pdf'),
'bsml41':('BSML','Four processor parallel construction and projection','bsml-lang.github.io/documents/bsml-0.5_manual.pdf')}
labels={k:[name,descr+' / CPython WASI'] for k,(name,descr,_) in meta.items()}
def bs(expr,i):
 return 'open Bsml\nlet x = mkpar (fun j -> '+expr+')\nlet () = print_int (proj x '+str(i)+')'
def cs(body):
 return 'shape [4] A; int:A x; int:A y; main(){with(A){'+body+'}printf("%d",[2]y);}'
def rewrite(first,rules):
 return '[initial]\n'+first+'\n[rules]\n'+rules+'\n[translation]\na > A\nb > B\n'
controls={'cnis41':[(rewrite('a0 b3','a0 > a+ a=\nb? > b-'),'AAB\n'),(rewrite('a1 a0','a? > b-\na0 > a='),'BA\n'),(rewrite('b2','b? > a+ b= a-'),'ABA\n')],
 'mtz41':[('65&','A'),('987+.','24'),('932-.','4'),('234<].','434')],
 'gpx41':[('5x13*p','A'),('10x75-p','A'),('2x132/p','B'),('65pp66p','AAB')],
 'chp41':[('def main\nflip\nmove 6\nflip\nout\nhalt','A'),('def main\nrun hi\nnext\nflip\nout\nhalt\ndef hi\nmove 6\nflip\nmove -6\nret','B'),('def main\nmove 6\nflip\npush\nzero\npop\nout\nhalt','@')],
 'bsml41':[(bs('j * j',3),'9'),(bs('j + 20',2),'22'),('open Bsml\nlet v = mkpar (fun p -> "ok")\nlet () = print_string (proj v 0)','ok')],
 'csta41':[(cs('x=7;y=x*6;'),'42'),(cs('x=6;y=x+8;'),'14'),(cs('x=25;y=x-8;'),'17')]}
bad=dict(cnis41=rewrite('z1','z0 > a='),mtz41='99999999&',gpx41='4x2-',chp41='def main\npop',bsml41=bs('j',5),csta41=cs('y=unknown;'))
def register(reg):
 for k,(_,_,url) in meta.items():reg(k,'python',['-B','/tools/spr52041a/guest.py',k],controls[k],url)
