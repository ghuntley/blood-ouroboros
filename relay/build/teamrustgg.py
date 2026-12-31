from itertools import groupby
def dog4(s):
 assert s.endswith('\n') and not s.startswith('"') and not s.endswith('"\n')
 sep='"'*max(3,max((sum(1 for _ in g)+1 for c,g in groupby(s) if c=='"'),default=3))
 return 'pln '+sep+chr(10)+s+sep+'\n'
wrap={'dog4':dog4}
labels={'dog4':['dog4','henriquecolini/dog4']}
def register(reg):
 reg('dog4','teamrustgg',[],[('put for p in [1 2 3] { put ($p * 10) }','60'),('pln { put 3; put 4 }','7\n'),('pln """C:\\dir\\$file"""','C:\\dir\\$file\n')],'github.com/henriquecolini/dog4')
