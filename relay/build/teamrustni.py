def kcats(s):
 import re
 parts=re.split(r'("|\\(?=[nt]))',s)
 return ' '.join((str(ord(p))+' chr print') if i%2 else '"'+p+'" print' for i,p in enumerate(parts) if p)+'\n'
wrap={'kcats':kcats}
labels={'kcats':['Kcats','zowepsilon/kcats']}
def register(reg):
 reg('kcats','teamrustni',[],[('6 7 * print','42'),('"ab" "cd" concat print','abcd'),('34 chr print','"'),('11 3 - print','8')],'github.com/zowepsilon/kcats')
