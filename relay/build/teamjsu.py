from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
def yangho(s):
 assert "'" not in s and s.endswith('\n') and '\n' not in s[:-1]
 return "NOILIENTUC '"+s[:-1]+"' IM"
def packed(s,lang):
 tail=''
 if lang=='floip' and s.endswith('\n'):s,tail=s[:-1],'\n'
 terms=[]
 for i,k in enumerate((65536,16384,4096,1024,256,64,16,4,1)):
  key='~U'+str(i)
  assert key not in s
  if chr(92)*k in s or terms:
   s=s.replace(chr(92)*k,key)
   terms.append((key,q(4*('~U'+str(i+1))) if k>1 else ('char(92)' if lang=='floip' else q(chr(92)))))
 if lang=='gfl':
  x='(:concat '+('"'+s.replace('"',chr(92)+'"')+'"')+')'
  for k,v in terms:x='(:replace '+x+' '+q(k)+' '+v+')'
  return x+'\n'
 for k,c in enumerate(('\'','"','\n','\t','\r')):
  if c in s:
   key='~UX'+str(k)
   assert key not in s
   s=s.replace(c,key)
   terms.append((key,'char('+str(ord(c))+')'))
 x='concatenate('+q(s)+')'
 for k,v in terms:x='substitute('+x+','+q(k)+','+v+')'
 return '@('+x+')'+tail
wrap=dict(fra=lambda s:'return '+q(s)+';\n',yangho=yangho,gfl=lambda s:packed(s,'gfl'),floip=lambda s:packed(s,'floip'))
rows=[
 ('fra','Fradual','@hypecaves/compiler','github.com/hypecavess/compiler',('return 6*7;','42'),('return "a"+"b";','ab'),'return (;'),
 ('gfl','GraphFlow Language expressions','@graphlabshq/gfl','npmjs.com/package/@graphlabshq/gfl',('(:multiply 6 7)','42'),('(:concat "x" "y")','xy'),'(:add ('),
 ('floip','FLOIP Expressions','@floip/expression-evaluator','npmjs.com/package/@floip/expression-evaluator',('@(6*7)','42'),('@(substitute("xx","x","ab"))','abab'),'@(concatenate(())'),
 ('yangho','YanghoScript','yanghoscript','github.com/hoachnt/YanghoScript',('NOILIENTUC 6 * 7 IM','42\n'),("NOILIENTUC 'hi' IM",'hi\n'),'NOILIENTUC "bad" IM'),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsu-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
