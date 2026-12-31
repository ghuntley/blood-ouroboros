from teamjsv import packed
D='__INSERT_TABLE__'
def expand(d):return ''.join(f'{c:08b}'[::-1] for c in d.encode())
class Program(str):pass
def liberation(s):
 x=Program('.-'+D.join(map(expand,s.split(D))))
 x.target=s
 return x
def xpath_static(value):
 extra=[]
 for i,c in enumerate(sorted(set(c for c in value if ord(c)>127))):
  key='~C'+str(i)+'~'
  assert key not in value
  value=value.replace(c,key)
  codes=','.join(map(str,c.encode()))
  extra.append((key,codes))
 value=packed(value,'xpath')[:-1]
 for key,codes in extra:value="fn:replace("+value+",'"+key+"',fn:codepoints-to-string(("+codes+")))" 
 return "fn:string-join(for $t in fn:string-join(for $x in 0 to 255 return fn:string-join(for $i in (1,2,4,8,16,32,64,128) return fn:string($x idiv $i mod 2),''),'') return fn:string-join(for $v in fn:string-to-codepoints("+value+") return fn:substring($t,8*$v+1,8),''),'' )"
def xpath(item):
 a,b=item.target.split(D)
 expr="fn:translate('"+D+"','01','~z')"
 for c in '0123456789Xabcdef':
  char={'0':'~','1':'z'}.get(c,c)
  expr="fn:replace("+expr+",'"+char+"','"+expand(c)+"')"
 return "fn:concat('.-',"+xpath_static(a)+","+expr+","+xpath_static(b)+")\n"
from goteamh import safe
def dustlang(s):return safe(s).replace('$',r'\u0024')+'\n'
wrap={'liberation':liberation,'xpath':xpath,'dustlang':dustlang}
rows=[('liberation','Liberation','Hakerh400 / QuickJS','esolangs.org/wiki/Liberation',('#.#-1. 1.#-01000010','B'),('#.#-0.1 0.1-10000010','A'),'.-1 .-0')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsam-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
