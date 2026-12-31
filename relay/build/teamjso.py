from json import dumps
def royal(s):
 esc=dumps(s)[1:-1].replace(chr(92)+chr(34),r'\u0022').replace(chr(96),r'\u0060').replace(')(',r')\u0028')
 return '+(`'+dumps(esc)[1:-1]+'`,``)\n'
def requestscript(s):
 return 'request Demo {return '+dumps(s,ensure_ascii=False).replace('$'+'{','\\$'+'{')+'}\n'
wrap=dict(royal=royal,requestscript=requestscript)
rows=[
 ('royal','RoyalScript','royalscript','github.com/jweinst1/Royalscript',('*(6,7)','42'),('+(`hi`,`!`)','hi!'),'+((,``)'),
 ('requestscript','RequestScript','requestscript','github.com/qualletio/requestscript-js',('request Demo {return 6*7}','42'),('request Demo {return (1+2)*2}','6'),'request Demo {return (}'),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjso-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
