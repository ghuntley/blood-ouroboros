def sasl(s):
 assert s.endswith('\n') and '"' not in s
 return '"'+s[:-1]+'"\n'
wrap={'sasl':sasl}
labels={'sasl':['SASL','dvdvgt/SASL-rs']}
def register(reg):
 reg('sasl','teamrustmc',[],[('def sq x = x*x . sq 6','36\n'),('"Hi"','Hi\n'),('"a\nb"','a\nb\n')],'github.com/dvdvgt/SASL-rs')
