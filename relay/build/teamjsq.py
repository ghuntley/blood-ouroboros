from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def pack(s,lang):
 terms=[]
 for i,k in enumerate((65536,16384,4096,1024,256,64,16,4,1)):
  key='~Qx'+str(i)
  assert key not in s
  if chr(92)*k in s or terms:
   s=s.replace(chr(92)*k,key)
   terms.append((key,4*('~Qx'+str(i+1)) if k>1 else chr(92)))
 x=q(s)
 if lang=='velo':x=x.replace('{','\\{').replace('}','\\}')
 if lang=='nile':x=x.replace('{','{{').replace('}','}}')
 for a,b in terms:
  if lang=='shasta':x='(join (split '+x+' '+q(a)+') '+q(b)+')'
  elif lang=='velo':x='join(split('+x+','+q(a)+'),'+q(b)+')'
  else:x='replace('+x+','+q(a)+','+q(b)+')'
 return x
wrap={
 'shasta':lambda s:pack(s,'shasta')+'\n',
 'nile':lambda s:'print('+pack(lf(s),'nile')+')\n',
 'velo':lambda s:'print('+pack(lf(s),'velo')+')\n',
 'gg':lambda s:'spawn {broadcast('+q(lf(s))+');}\n',
 'noxora':lambda s:'nxr.say('+q(lf(s))+')\n',
 'rip':lambda s:'say '+q(lf(s)).replace('$'+'{','\\$'+'{')+'\n',
}
rows=[
 ('shasta','Shasta','shasta-lang','github.com/jacobofbrooklyn/shasta',('(* 6 7)','42'),('(join (split "xx" "x") "ab")','abab'),'('),
 ('nile','Nile','nile-lang','github.com/nile-lang/nile',('print(6*7)','42\n'),('print(replace("xx","x","ab"))','abab\n'),'print('),
 ('velo','VelloScript','velo-lang','github.com/iagolirapasssos/velo-lang',('print(6*7)','42\n'),('print(join(split("xx","x"),"ab"))','abab\n'),'print('),
 ('gg','GGLang','gglang','npmjs.com/package/gglang',('spawn {broadcast(6*7);}','42\n'),('spawn {broadcast("hi");}','hi\n'),'spawn {broadcast(;}' ),
 ('noxora','Noxora','noxora','npmjs.com/package/noxora',('nxr.say(6 * 7)','42\n'),('nxr.say("hi")','hi\n'),'nxr.say('),
 ('rip','RipCode','ripcode','github.com/johnrippy1980/ripcode',('say 6 * 6','36\n'),('say "hi"','hi\n'),'say ('),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsq-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
