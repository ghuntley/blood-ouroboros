def arn(s):
 assert s == s.strip()  # Arn sprintf trims external whitespace.
 assert '\r' not in s and '\t' not in s and '~Q' not in s
 s=s.replace('"','~Q')
 pairs=[]
 for i,k in enumerate((16384,4096,1024,256,64,16,4,1)):
  key='~N'+str(i)
  assert key not in s
  if chr(92)*k in s or pairs:
   s=s.replace(chr(92)*k,key)
   pairs.append((key,('"'+4*('~N'+str(i+1))+'"') if k>1 else r'("\x":{)'))
 x='"'+s+'"'
 for key,value in pairs:x='(('+x+' :! "'+key+'") :| '+value+')'
 return '('+x+r' :! "~Q") :| ("a\"":})'+'\n'
wrap={'arn':arn}
rows=[
 ('arn','Arn','arn-language','github.com/ZippyMagician/Arn',('6*7','42'),('("xx" :! "x") :| "ab"','abab'),'badvar'),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsn-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
