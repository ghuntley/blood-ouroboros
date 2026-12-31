from json import dumps
def nrpl(s):
 assert '"' not in s
 return '"'+s+'"\n'
def lit(s,n):
 if n=='xpath':
  parts=s.split(chr(39))
  if len(parts)==1:return "'"+s+"'"
  sep=','+chr(34)+chr(39)+chr(34)+','
  return 'fn:concat('+sep.join("'"+p+"'" for p in parts)+')'
 x=dumps(s,ensure_ascii=False)
 if n=='obs':return x
 return "'"+x[1:-1].replace(r'\"',r'\u0022').replace("'",r"\'")+"'"
def packed(s,n):
 terms=[]
 for i,k in enumerate((65536,16384,4096,1024,256,64,16,4,1)):
  key='~V'+str(i)
  assert key not in s
  if chr(92)*k in s or terms:
   s=s.replace(chr(92)*k,key)
   terms.append((key,4*('~V'+str(i+1)) if k>1 else chr(92)))
 x=lit(s,n)
 for a,b in terms:
  if n=='xpath':x='fn:string-join(fn:tokenize('+x+','+lit(a,n)+'),'+lit(b,n)+')'
  else:x+='.replace('+lit(a,n)+','+lit(b,n)+')'
 return x if n=='fhir' else x+'\n'
wrap={n:lambda s,n=n:packed(s,n) for n in ['xpath','fhir','obs']}
wrap['nrpl']=nrpl
rows=[
 ('nrpl','NRPL','nrpl','gitlab.com/navlost/nrpl',('6 7 *','42'),('"a" "b" +','ab'),'('),
 ('fhir','FHIRPath','@fhirjs/fhirpath','github.com/panates/node-fhirjs',('6*7','42'),("'xx'.replace('x','ab')",'abab'),'('),
 ('xpath','XPath 2.0','xpath2.js','github.com/ilinsky/xpath2.js',('6*7','42'),("fn:string-join(fn:tokenize('xx','x'),'ab')",'abab'),'('),
 ('obs','Obsidian Bases expressions','obsidian-bases-expression','github.com/callumalpass/obsidian-bases-expression',('6*7','42'),('"xx".replace("x","ab")','abab'),'('),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsv-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
