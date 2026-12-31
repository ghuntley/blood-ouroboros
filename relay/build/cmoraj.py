def breezeinigo(s):
 t=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
 return 'print "'+t+'";\n'
wrap={'breezeinigo':breezeinigo}
labels={'breezeinigo':['BreezeLang (INIGO-7)','INIGO-7/BreezeLang']}
def register(reg):
 reg('breezeinigo','cmorajbreezeinigo',[],[('print 6*7;\n','42'),('x=3; print x+8;\n','11'),(breezeinigo('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/INIGO-7/BreezeLang')
