from math import isqrt
D='__INSERT_TABLE__'
def letter(n):
 k=isqrt(n)
 return 'Χ'+'ι'*k+'θ'+'ι'*(n-k*k)+'Υ'
def ixqus(s):
 assert s.endswith('\n') and set(s.replace(D,''))<=set('0123456789.\n')
 defs=''.join('Ι'+c+letter(ord(c))+'Θ' for c in '0123456789.')
 return defs+'ΙΝ'+letter(10)+'Θ'+s.replace('\n','Ν')+'\n'
wrap={'ixqus':ixqus}
labels={'ixqus':['ΙΧΘΥΣ','Charles Horn / independent Python implementation']}
def register(reg):
 reg('ixqus','python',['-B','/tools/mineix/run.py'],[('ιιιθθυ','81\n'),('ΙaιιΘΙaιυΘaa','3\n6\n'),('ΙbχυΘbb','0\n'),('ΙaΙbιυΘΘabb','1\n2\n'),(ixqus('3.14\n'),'3.14\n')],'github.com/hornc/ixqus/tree/72242894d9448607a9aa5546e7b141d51a07a7b7')
