from json import dumps
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def virt(s):
 assert "'" not in s
 return "out.print('"+lf(s)+"')\n"
def ak(s):
 s=lf(lf(s))
 return 'class chalu bol "'+s.replace('"','"+\'"\'+"')+'"; class khatam\n'
def cdev(s):
 return "<program print('"+lf(s).replace('\\','\\\\').replace("'","\\'")+"') </program>\n\n"
def hydro(s):
 s=lf(s)
 terms=[]
 for i,k in enumerate((65536,16384,4096,1024,256,64,16,4,1)):
  key='~S'+str(i)
  assert key not in s
  if chr(92)*k in s or terms:
   s=s.replace(chr(92)*k,key)
   terms.append((key,4*('~S'+str(i+1)) if k>1 else chr(92)))
 x=dumps(s,ensure_ascii=False)
 for a,b in terms:x+='.split('+dumps(a)+').join('+dumps(b)+')'
 return 'console.log('+x+')\n'
wrap=dict(hydro=hydro,ak=ak,virt=virt,cdev=cdev)
rows=[
 ('ak','AKLang','aklang','github.com/AkshatOP/aklang',('class chalu bol 6*7; class khatam','42\n\n'),('class chalu bol "x"+"y"; class khatam','xy\n\n'),'bol ('),
 ('virt','VirtLang','@kasz/virtlang','github.com/dev-kas/VirtLang',('out.print(6*7)','42\n'),('out.print((6+1)*5)','35\n'),'out.print('),
 ('cdev','CDev','cdev-lang','github.com/KianGamer1393/cdev-lang',('<program print(6*7) </program>','42\n'),('<program print((6+1)*5) </program>','35\n'),'<program print(( </program>'),
 ('hydro','HydroScript','hydroscript','github.com/HydroScript/HydroScript',('console.log(6*7)','42\n'),('console.log("xx".split("x").join("ab"))','abab\n'),'console.log('),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjss-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
