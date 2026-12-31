from json import dumps
import re
def entropy(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+')\n'
def tinyjs(s):
 # Tiny processes backslash escapes before evaluating string expressions.
 # End a literal after each backslash to keep adjacent characters separate.
 parts=re.findall(r"""[^"\\]*\\|[^"\\]+|" """.strip(),s)
 assert ''.join(parts)==s
 return '+'.join("'\"'" if p=='"' else '"'+p+'"' for p in parts)+';\n'
wrap=dict(tinyjs=tinyjs,entropy=entropy,aster=lambda s:dumps(s,ensure_ascii=False)+'\n')
rows=[
 ('entropy','EntropyScript','entropy-script','github.com/Entropy-Games/entropy-script',('print(6*7)','42\n'),('print("a"+"b")','ab\n'),'print('),
 ('tinyjs','Tiny','@tsukiroku/tiny','github.com/tsukiroku/tiny',('6*7;','42'),('"a"+"b";','ab'),'(;'),
 ('aster','Asterdoc expressions','@asterdoc/expr','github.com/asterdoc/asterdoc',('6*7','42'),('"a"+"b"','ab'),'('),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsx-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
