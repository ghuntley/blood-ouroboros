import re
def emit(n):
 a,b=divmod(n,10)
 return '`'+str(a)+'~9P.'+'P'*b+'}`'
def beeswax(s):
 assert s.isascii()
 # Only the table marker is exempt from encoding. Its expansion is hex and X.
 def replace(m):
  c=m[0]
  if len(c)>1:return c
  return '`N`' if c=='\n' else emit(ord(c))
 return '_`'+re.sub(r'__INSERT_TABLE__|[_*\\/`;"\n\r]',replace,s)+'`;\n'
wrap={'beeswax':beeswax}
labels={'beeswax':['Beeswax','Local']}
def register(reg):
 reg('beeswax','python',['-B','/tools/beeswax48/run.py'],[
 ('_6~7.{;','42'),('_3F+{N9~7+{;','6\n16'),('_8F.P}N;','A\n'),('_`ABC;ignored','ABC'),
 (beeswax('A*`_/\\;"\n'),'A*`_/\\;"\n')],'github.com/m-lohmann/BeeswaxEsolang.jl/tree/39ff83011a0d7f144bbf2cff27ddcae0dd659a56')
