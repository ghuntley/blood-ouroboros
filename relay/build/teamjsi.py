from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def kexra(s):
 assert '"' not in s
 return 'say "' + lf(s) + '"\n'
wrap={
 'kexra':kexra,
 'synax':lambda s:'print '+q(lf(s))+'\n',
 'krasl':lambda s:'print('+q(lf(s)).replace('{','\\{').replace('}','\\}')+')\n',
 'rill':lambda s:q(s).replace('{','{{').replace('}','}}')+'\n',
 'milktea':lambda s:q(s)+';\n',
}
rows=[
 ('kexra','Kexra','kexra','npmjs.com/package/kexra',('say 6*7','42\n'),('say "hi"','hi\n'),'say ('),
 ('synax','Synax','@user-synax/synax','npmjs.com/package/@user-synax/synax',('print 6 * 7','42\n'),('print (1+2)*2','6\n'),'print ('),
 ('krasl','Krasl','@krasl/krasl','github.com/Kevin-Roa/krasl',('print(6 * 7)','42\n'),('print("abc")','abc\n'),'print('),
 ('milktea','Milktea','milktea','github.com/susisu/milktea',('6 * 7;','42'),('(1+2)*2;','6'),'(;'),
 ('rill','Rill','@rcrsr/rill','github.com/rcrsr/rill',('6 * 7','42'),('(1+2)*2','6'),'('),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsi-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
