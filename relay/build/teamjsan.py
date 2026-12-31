from teamjsv import packed,lit
from string import ascii_letters,digits
D='__INSERT_TABLE__'
ALPHA='0123456789Xabcdef'
def emit(c):return 'q'+c+' '
def desc(s):
 chars=sorted(set(s.replace(D,'')+ALPHA),key=lambda c:(c!=' ',c))
 assert s.isascii() and 'q' not in chars
 free=iter(c for c in ascii_letters if c not in chars)
 names={c:'q'+(c if c in ascii_letters+digits+'_' else next(free))+' ' for c in chars}
 suffix='x;'+''.join(name+'x='+''.join('1'+b for b in f'{ord(c):08b}'[::-1])+'x;' for c,name in names.items())
 return names,suffix
class Program(str):pass
def imtx(s):
 names,suffix=desc(s)
 x=Program('main x='+D.join(''.join(map(names.get,v)) for v in s.split(D))+suffix)
 x.target=s
 return x
def fhir(item):
 names,suffix=desc(item.target)
 x=packed(item.target,'fhir')
 for c,name in names.items():x+='.replace('+lit(c,'fhir')+','+lit(name,'fhir')+')'
 return "'main x=' & "+x+" & '"+suffix+"'"
wrap={'imtx':imtx,'fhir':fhir}
rows=[('imtx','Intramodular Transaction','Hakerh400 / QuickJS','esolangs.org/wiki/Intramodular_Transaction',('main x=? 1x 110x 100x;','\x01'),('main x= f f x;f x=11x;','\x03'),'main x=y;')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsan-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
