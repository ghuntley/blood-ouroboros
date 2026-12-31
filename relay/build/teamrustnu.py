def micron(s):
 assert s.endswith('\n')
 text=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t')
 return 'p:"'+text+'"\n'
wrap={'micron':micron}
labels={'micron':['Micron','loyston500/micron-rust']}
def register(reg):
 reg('micron','teamrustnu',[],[('p:a:14 28','42\n'),('p:"Hi"','Hi\n'),('w:c:65','A'),('p:x:"abc" 1','b\n')],'github.com/loyston500/micron-rust')
