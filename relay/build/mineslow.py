def slowpy(s):
 assert s.endswith('\n')
 out=[]
 for i,line in enumerate(s[:-1].split('\n')):
  assert not line.startswith('`') and not line.endswith('`')
  t='`'+line+'`'
  if ' ' in line:
   assert '=' not in line
   out.append('let x'+str(i)+' = '+t)
   t='x'+str(i)
  out.append('_out '+t)
 return '\n'.join(out)+'\n'
wrap={'slowpy':slowpy}
labels={'slowpy':['Slow','emilarner/slow-python']}
def register(reg):
 reg('slowpy','python',['-B','/tools/mineslow/run.py'],[('let i = 0\nwhile (3 > i)\n _out i\n i++\nend\n','0\n1\n2\n'),('let n = 7\n_out n','7\n'),(slowpy('a"b\\c d\nnext\n'),'a"b\\c d\nnext\n')],'github.com/emilarner/slow-python/tree/b06127635a327736d2e02c01b2691ee5b635fe33')
