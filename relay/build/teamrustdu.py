def vl(s):
 assert not s.endswith('\\')
 return 'i'+s.replace(';','\\;')+';w\n'
wrap={'vl':vl}
labels={'vl':['VL','Roybie/VL-interpreter']}
def register(reg):
 reg('vl','teamrustdu',[],[('i6;I7;*w','42'),('ihello, world!;w','hello, world!'),('ia\\;b;w','a;b')],'github.com/Roybie/VL-interpreter')
