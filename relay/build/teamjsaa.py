wrap={}
rows=[('ecnart','ƎↃИAЯT','Hakerh400 / QuickJS','esolangs.org/wiki/%C6%8E%E2%86%83%D0%98A%D0%AFT',('main(x): f(3) f(0): 1 f(n+1): 2 + f(n)','7'),('main(x): 0000000999999999999999999999 + 1','1000000000000000000000'),'main(x): missing')]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsaa-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
