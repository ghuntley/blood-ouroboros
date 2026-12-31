import json
D='__INSERT_TABLE__'
plans=[
 ('myancode','pizza11','meowscripts'),
 ('maplscript','ipck11','jitterbit'),
 ('willet','tower11','ragelang'),
 ('iced','nlist11','atnum00')]
def dice(i):
 candidates=[]
 for b,init in [(0,'NnNn'),(65,'nNnN'),(32,'Empty_')]:
  tens=round((i-b)/10);ones=i-b-10*tens
  candidates.append(init+'\n'+('@id\n'*tens if tens>0 else '@dd\n'*(-tens))+('@nd\n'*ones if ones>0 else '@nt\n'*(-ones))+'div\n')
 return min(candidates,key=len)
codes={
 'tower11':[f'{i} ^ ' for i in range(256)],
 'owos11':[f'l {i>>4:x};l {i%16:x};hexmult;print;' for i in range(256)],
 'pizza11':[f'{i:X}`' for i in range(256)],
 'ipck11':[dice(i) for i in range(256)]}
def table(d,k):
 if k=="nlist11":return d.translate({i:f"@{i}$" for i in range(128)})
 if k not in codes:return d
 return d.translate(dict(enumerate(codes[k])))
class Program(str):pass
class Relative(Program):
 # Numlist displacements depend on the absolute instruction index.
 def replace(self,needle,data,*args):
  if needle!=D:return super().replace(needle,data,*args)
  import io
  out=io.StringIO()
  for i,c in enumerate(self.payload.replace(needle,data)):out.write('-'+str(i+ord(c))+' ')
  return out.getvalue()+'\n'
def source(k,s):
 if k=='nlist11':
  p=Relative(D);p.payload=s;return p
 text=D.join(table(x.encode().decode('latin1'),k) for x in s.split(D))
 if k=='tower11':text=text[:-2]+'@ say'
 if k=='ipck11':text=text[:-1]
 p=Program(text+'\n');p.payload=s
 return p
def emit(h,p):
 from teamrustuzwarden import myancode_single
 from goteamngb import mapl
 from goteamngw import willet
 from teamjsiljm import iced
 s=p.payload.encode().decode('latin1')+'\n'
 if h=='myancode':
  return myancode_single(s)[:-1]+".replace(/[^]/g,function(c){return c.charCodeAt(0).toString(16).toUpperCase()+String.fromCharCode(96)})\n"
 if h=='willet':
  return willet(s)[:-2]+".split('').map(#(c) => c.charCodeAt(0)).join(' ^ ') + ' @ say')\n"
 if h=='iced':
  return iced(p.payload.raw+"\n").replace("console.log out\n","vals = (out.replace /[^]/g, (c) -> '@'+c.charCodeAt(0)+'$')+String.fromCharCode(10)\nfor i in [0...vals.length] by 4096\n  std.out.puts vals.slice(i,i+4096).replace /[^]/g, (c,j) -> '-'+(i+j+c.charCodeAt(0))+' '\nconsole.log ''\n")
 if h=='maplscript':
  t=mapl(s[:-1])[len('leaf text = '):-len('; print text;\n')]
  t=t[:-1]+'\\x0a'+t[-1]
  vals='|'.join(codes['ipck11']).replace('\n','\\x0a')
  return "leaf text = (function(a){return "+t+".replace(/[^]/g,function(c){return a[c.charCodeAt(0)]}).slice(0,-1)})('"+vals+"'.split('|')); print text;\n"
def charm(body):
 return 'mainmodule hello { mainchare main { entry main(CkArgMsg*); }; };\n#include "hello.h"\nmain::main(CkArgMsg *m) { '+body+' delete m; CkExit(); }\n#include "hello.def.h"\n'
def charm_source(s):
 if isinstance(s,Program):
  assert ')b11"' not in s.payload
  return charm('for (unsigned char c : std::string(R"b11('+s.payload+')b11")) CkPrintf("l %x;l %x;hexmult;print;", c>>4, c%16); CkPrintf("\\n");')
 assert ')b11"' not in s
 return charm('CkPrintf("%s",R"b11('+s+')b11");')
def fj(program,root='main'):
 return '"hello" < '+root+'\n{\n'+program+'\n}\n*\n"GRUNNUR"\n;\n'
def proc(name,body):
 return name+' -> stef(;) stofn '+body+' stofnlok'
def fj_source(s):
 return fj(proc('main','skrifastreng(;'+json.dumps(s,ensure_ascii=False)+'),'))
from functools import partial
wrap={k:partial(source,k) for h,k,t in plans}
wrap.update(owos11=partial(source,'owos11'),charm11=charm_source,fjol11=fj_source)
hosts={h:partial(emit,h) for h,k,t in plans}
def wiki(title,pin):return 'esolangs.org/w/index.php?title='+title+'&oldid='+str(pin)
specs={
 'nlist11':('Numlist','Signed instruction displacements and Unicode output',wiki('Numlist',138564),[('-52','4'),('2 -97 -67 -69','AB'),('-72 -102 -110 -111 -115','Hello')],'7x'),
 'tower11':('Tower','Row movement, message and arithmetic collapse, clipboard',wiki('Tower',96983),[('6 ^ 7 * say','42'),('84 ^ 111 ^ 119 ^ 101 ^ 114 @ say','Tower'),('21 get ^ set + say','42')],'unknown'),
 'pizza11':('Pizza Delivery','Square movement, tile operations, hex literals and output',wiki('Pizza_Delivery',203503),[('41`d42`a`.','ABA'),('20*+`','A'),('41:R`','N')],':Z'),
 'ipck11':('Interprogck8','Deterministic accumulator arithmetic and character output',wiki('Interprogck8',195325),[('nNnN\n@nd\ndiv\n','B'),('Empty_\n@id\n@id\ndiv\n','4'),('nNnN\n@dd\n@nt\ndiv\ndiv\n','66')],'typo\n'),
 'owos11':('OwoScript','Descriptive stack syntax, hex append, arithmetic and comparisons',wiki('OwoScript',106978),[('literal 6; lit 7; mult; printnum;','42'),('l 4;l 1;hexmult;print;','A'),('l a;dupe;add;l 3;sub;printnum;','17')],'x;'),
 'charm11':('CHARM++','Main chare interface and constructor, integer declarations, CkPrintf and exit','github.com/charmplusplus/charm/tree/bb96a53b110aae209f1713cee69b25f6428fe600/examples/charm%2B%2B/hello',[(charm('int x = 6; CkPrintf("%d", x*7);'),'42'),(charm('CkPrintf("%c", 60+5);'),'A'),(charm('CkPrintf("Hello"); CkPrintf("!");'),'Hello!')],charm('missing();')),
 'fjol11':('Fjölnir','Root and procedure bindings, nested calls and GRUNNUR string output','en.wikipedia.org/w/index.php?title=Fj%C3%B6lnir_(programming_language)&oldid=1307970984',[(fj_source('Hello'),'Hello'),(fj(proc('main','part(;),part(;),')+', '+proc('part','skrifastreng(;"A"),')),'AA'),(fj(proc('x','y(;),skrifastreng(;"Z"),')+', '+proc('y','skrifastreng(;"X"),skrifastreng(;"Y"),'),'x'),'XYZ')],fj(proc('main','missing(;),')))}
labels={k:[n,t+' / CPython WASI'] for k,(n,t,*_) in specs.items()}
def register(reg):
 for k,(_,_,ref,tests,bad) in specs.items():reg(k,'python',['-B','/tools/spr52011a/main.py',k],tests,ref)
