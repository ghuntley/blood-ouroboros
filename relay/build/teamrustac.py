def stacky(s):
 assert ';' not in s
 return '\n'.join(('print "' if i==s.count('\n') else 'println "')+x+'"' for i,x in enumerate(s.split('\n')))
wrap={'stacky':stacky}
labels={'stacky':['Stacky','stacky']}
def register(reg):
 reg('stacky','teamrustac',[],[('push 6\npush 7\nmul\nprint','42'),('print "Hi"','Hi')],'github.com/stacky-language/stacky')
