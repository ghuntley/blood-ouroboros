def kronk(s):
 assert s.endswith('\n') and '"' not in s and s.isascii()
 return 'print "'+s[:-1]+'";\n'
wrap={'kronk':kronk}
labels={'kronk':['Kronk','BradenEverson/kronk']}
def register(reg):
 reg('kronk','teamrustmr',[],[('print 6*7;', '42\n'),('print "Hi";','Hi\n'),('print 14+28;', '42\n')],'github.com/BradenEverson/kronk')
