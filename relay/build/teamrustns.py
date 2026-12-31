def jsl(s):
 assert s.endswith('\n') and len(s.split())==1 and s.split()[0]==s[:-1]
 return 'str '+s[:-1]+' put\n'
wrap={'jsl_nyzd':jsl}
labels={'jsl_nyzd':['Jsl (nyzd)','nyzd/jsl']}
def register(reg):
 reg('jsl_nyzd','teamrustns',[],[('str Hello put','Hello\n'),('6 7 mul put','42\n'),('10 4 minus put','-6\n'),('2 dup add put','4\n')],'github.com/nyzd/jsl')
