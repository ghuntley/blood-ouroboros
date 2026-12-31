def stellar(s):
 assert s.isascii() and s.endswith('\n')
 return 'print "'+s[:-1].replace('"','" + \'"\' + "')+'";\n'
wrap={'stellar_j':stellar}
labels={'stellar_j':['Stellar','jshuk-7/stellar']}
def register(reg):
 reg('stellar_j','teamrustoa',[],[('let x=41; print x+1;','42\n'),('print "a" + \'"\' + "b";','a"b\n'),('print "x" + 3;','x3\n'),('if (true) { print 6; }','6\n')],'github.com/jshuk-7/stellar')
