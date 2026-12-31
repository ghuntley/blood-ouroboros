from json import dumps
def pack(s,fn):
 terms=[]
 for i,k in enumerate((16384,4096,1024,256,64,16,4,1)):
  key='~M'+str(i)
  assert key not in s
  if chr(92)*k in s or terms:
   s=s.replace(chr(92)*k,key)
   terms.append((key,(4*("~M"+str(i+1)) if k>1 else chr(92))))
 x=dumps(s,ensure_ascii=False)
 for a,b in terms:x=fn+'('+x+','+dumps(a)+','+dumps(b)+')'
 return x
def amr(s):
 assert s.endswith('\n')
 return 'show '+dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={
 'amr':amr,
 'littlewing':lambda s:pack(s,'REPLACE')+'\n',
 'fazer':lambda s:pack(s,'str_replace')+' ->> print\n',
}
rows=[
 ('amr','Amr','amr-lang','github.com/AmrElsherbiny88/My-Lang-',('show 6 * 7','42\n'),('show (1+2)*2','6\n'),'show ('),
 ('littlewing','Littlewing','littlewing','github.com/brielov/littlewing',('6 * 7','42'),('REPLACE("xx","x","ab")','abab'),'('),
 ('fazer','Fazer','fazer-lang','github.com/viced-1920/fazer-lang',('6 * 7 ->> print','42'),('str_replace("xx","x","ab") ->> println','abab\n'),'@'),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsm-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
