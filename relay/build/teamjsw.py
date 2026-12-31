from json import dumps
def lit(s,n):
 if n=='spel':return "'"+s.replace("'","''")+"'"
 if n=='vega':return dumps(s,ensure_ascii=False)
 x=s.replace(chr(92),chr(92)*2).replace("'",r"\'")
 if n=='elo':x=x.replace('\n',r'\n')
 if n=='symel':assert '\n' not in s and '\r' not in s
 return "'"+x+"'"
def packed(s,n):
 terms=[]
 for i,k in enumerate((65536,16384,4096,1024,256,64,16,4,1)):
  key='~W'+str(i)
  assert key not in s
  if chr(92)*k in s or terms:
   s=s.replace(chr(92)*k,key)
   terms.append((key,4*('~W'+str(i+1)) if k>1 else chr(92)))
 x=lit(s,n)
 for a,b in terms:
  if n=='spel':x+='.replace('+lit(a,n)+','+lit(b,n)+')'
  elif n=='elo':x='replaceAll('+x+','+lit(a,n)+','+lit(b,n)+')'
  else:x='join(split('+x+','+lit(a,n)+'),'+lit(b,n)+')'
 return x
wrap={n:lambda s,n=n:packed(s,n) for n in ['elo','vega','spel']}
wrap['survey']=lambda s:lit(s,'survey')+'\n'
wrap['symel']=lambda s:lit(s,'symel')+'\n'
rows=[
 ('spel','Spring Expression Language','@agentix-e/spel-ts','github.com/AgentiX-E/spel-ts',('6*7','42'),("'xx'.replace('x','ab')",'abab'),'('),
 ('symel','Symfony ExpressionLanguage','@andreasnicolaou/typescript-expression-language','github.com/andreasnicolaou/typescript-expression-language',('6*7','42'),("'x' ~ 'y'",'xy'),'('),
 ('elo','Elo','@enspirit/elo','github.com/enspirit/elo',('6*7','42'),("replaceAll('xx','x','ab')",'abab'),'('),
 ('vega','Vega expressions','vega-expression / vega-interpreter','github.com/vega/vega',('6*7','42'),("join(split('xx','x'),'ab')",'abab'),'('),
 ('survey','SurveyJS expressions','survey-expression','github.com/Esposter/Esposter',('6*7','42'),("'a'+'b'",'ab'),'('),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsw-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
