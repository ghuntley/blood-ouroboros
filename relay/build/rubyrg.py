def pxem(s):
 return s.replace('.','..p')+'.p\n'
wrap={'pxem':pxem}
labels={'pxem':['Pxem','wktk/rpxem']}
def register(reg):
 reg('pxem','ruby',['--disable-gems','/tools/rubyrg/main.rb'],[('AB.+.n','131'),('abc.v.p','cba'),('a..pb.p','a.b')],'github.com/wktk/rpxem')
