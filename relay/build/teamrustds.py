from json import dumps
def amma(s):
 assert s.endswith('\n')
 return 'parayuka '+dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'amma':amma}
labels={'amma':['Amma','arxhr007/amma']}
def register(reg):
 reg('amma','teamrustds',[],[('parayuka 6*7','42\n'),('parayuka "Hi"','Hi\n'),('പറയുക "a\\nb"','a\nb\n')],'github.com/arxhr007/amma')
