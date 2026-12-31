import json,string
import ivy50633a as old
D='__INSERT_TABLE__'
chars='0123456789?;'
names={i:'%'+(chr(65+chars.index(chr(i))) if chr(i) in chars else 'q'+str(i)) for i in range(128)}
head=''.join('set '+v+' '+str(k)+'\n' for k,v in names.items())
def code(s):return s.translate({i:'out '+v+'\n' for i,v in names.items()})
class Program(str):pass
def bf(s):
 assert s.isascii()
 p=Program(head+D.join(code(v) for v in s.split(D)))
 p.raw=s
 return p
def table(d):return code(old.table(d,"memleek33"))
def lume(s):
 from teamjsga import lume as source
 t=s.raw.raw
 q=source(t+'\n')[5:-1]
 alphabet=sorted(set(t+'0123456789abcdefX'))
 values=[table(chr(i)) if chr(i) in alphabet else '' for i in range(128)]
 return 'let codes = '+json.dumps(values)+'\nto f(c) -> codes[c.charCodeAt(0)]\nshow '+json.dumps(head)+' + '+q+'.split("").map(f).join("") + '+json.dumps(code('\n')[:-1])+'\n'
wrap={'bfasm15':bf}
prior={'lumelang':lume}
labels={'bfasm15':['BFASM','Byte variables, arithmetic, comparison and output / C WASI']}
def register(reg):
 reg('bfasm15','arc53815d',[],[('set %x 65\nout %x','A'),('set %a 7\nset %b 10\nmul %a %b %a\nout %a','F'),('set %x 200\nset %y 3\ndiv %x %y %a\nout %a','B'),('set %x 66\nset %y 65\ncmp %x %y %e %g %l\nadd %y %g %y\nout %y','B')],'esolangs.org/w/index.php?title=BFASM&oldid=166861')
