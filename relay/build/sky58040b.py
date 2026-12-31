import json
D='__INSERT_TABLE__'
def enc(c):return 'newcaca\nnext\nrepeat%d\ninc\nout\n'%c
def table(d):return d.translate({i:enc(i) for i in range(1,128)})
class Code(str):pass
def emit(s):
 assert s.isascii() and '\0' not in s
 v=Code(D.join(map(table,s.split(D))))
 v.raw=s
 return v
def program(acts,body,calls):
 return ('#include <stdio.h>\nactive class Sink {\npublic:\n'+
         ''.join('virtual void '+k+'() { '+v+' }\n' for k,v in acts.items())+
         'private:\n@Sink() { '+body+' }\n};\nactive class Sender {\nprivate:\n@Sender() { Sink box; '+
         ''.join('box.'+k+'(); ' for k in calls)+'}\n};\nint main() { Sender task; return 0; }\n')
def sync(s):
 return program({'send':'for (const char *p = '+json.dumps(s.raw)+'; *p; ++p) printf("newcaca\\nnext\\nrepeat%d\\ninc\\nout\\n", *p);'},'accept send;',['send'])
wrap={'sync58040':sync,'caca58040':emit}
labels={'sync58040':['Synchronous C++','Active objects and finite rendezvous / CPython WASI'],'caca58040':['Caca','Indexed integer stack with repetition and conditions / C WASI']}
cc=[('cacaca8\nicacac\nicacan\nicacac\nicaca\n','A'),('repeat66\ninc\ncopy\nnext\ninc\nout\nprev\nout\n','CB'),('ifp\ninc\nifz\nrepeat70\ninc\nout\n','F'),(emit('A!'),'A!')]
sc=[(program({'x':'printf("%d", 6*7);'},'accept x;',['x']),'42'),(program({'a':'printf("A");','b':'printf("B");'},'select { accept a; || accept b; } accept a;',['b','a']),'BA'),(program({'j':'for (const char *s = "HI"; *s; ++s) printf("%d ", *s);'},'accept j;',['j']),'72 73 '),(sync(emit('Hi')),emit('Hi'))]
tests={'sync58040':sc,'caca58040':cc}
bad={'sync58040':[program({'a':'','b':''},'accept a;',['b']),program({'a':''},'accept b;',['b'])],'caca58040':['repeat3','bad','dec\nout']}
def register(reg):
 reg('sync58040','python',['-B','/tools/sky58040a/sync.py'],sc,'os.inf.tu-dresden.de/papers_ps/aigner-diplom.pdf#page=23')
 reg('caca58040','sky58040b',[],cc,'esolangs.org/w/index.php?title=Caca&oldid=207936')
