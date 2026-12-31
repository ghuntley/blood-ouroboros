import json
def limelambda(s):
 assert s.endswith('\n')
 return 'out := print '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'limelambda':limelambda}
labels={'limelambda':['Lime (ComedicChimera)','ComedicChimera/lime']}
def register(reg):
 reg('limelambda','python',['-B','/tools/pyilau/run.py'],[('out := print ((\\x.* x 7) 6)\n','42.0\n'),(limelambda('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/ComedicChimera/lime')
