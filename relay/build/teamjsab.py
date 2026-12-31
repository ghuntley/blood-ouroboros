from goteamx import single
D='__INSERT_TABLE__'
def emit(c):return str(ord(c))+','
def seclusion(s):
 a,b=s.split(D)
 assert b
 left=''.join(str(x)+',' for x in a.encode())
 right=','.join(map(str,b.encode()))
 return '!('+left+D+right+')\n'
def hangul(s):
 assert s.startswith('!(') and s.endswith(')\n')
 a,b=s[2:-2].split(D)
 def decode(t):return bytes(int(v) for v in t.split(',') if v).decode()
 value=single(decode(a)+D+decode(b))
 return "출력('!('+Array.from(unescape(encodeURIComponent("+value+")),c=>c.charCodeAt(0)).join(',')+')')\n"
wrap={'seclusion':seclusion}
rows=[('seclusion','Seclusion','Hakerh400 / QuickJS','esolangs.org/wiki/Seclusion',('!(65,66) 0 +','BB'),('!(65,66) ?{1+;0+}','AC'),'!(65,')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsab-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
