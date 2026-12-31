from goteamh import safe
D='__INSERT_TABLE__'
def emit(c):return f'{ord(c):08b}'[::-1]
class Program(str):pass
def encap(s):
 assert all(0<=ord(c)<=126 for c in s)
 x=Program('<00>-11'+D.join(''.join(map(emit,v)) for v in s.split(D)))
 x.target=s
 return x
def jsonata(item):
 chars=safe(''.join(map(chr,range(32,127)))).replace(chr(96),chr(92)+'u0060').replace('@',chr(92)+'u0040').replace('|',chr(92)+'u007c')
 return """($d:=$merge($map($split("""+chars+""",''),function($c,$i){{ $c : $join($reverse($split($pad($formatBase($i+32,2),-8,'0'),''))) }}));'<00>-11'&$join($map($split("""+safe(item.target)+""",''),function($c){$lookup($d,$c)})))\n"""
wrap={'encap':encap,'jsonata':jsonata}
rows=[('encap','Encapsulation','Hakerh400 / QuickJS','esolangs.org/wiki/Encapsulation',('<00>-1110000010','A'),('<00>-01; <01>-1101000010','B'),'?')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsah-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
