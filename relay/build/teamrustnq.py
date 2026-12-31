def gillian(s):
 assert s.endswith('\n') and '}' not in s
 return '"'+s[:-1]+'}\n'
wrap={'gillian':gillian}
labels={'gillian':['Gillian','ryanwebber/gillian']}
def register(reg):
 reg('gillian','teamrustnq',[],[('6A6*','42\n'),('3p*','9\n'),('5X','50\n'),('"hello}','hello\n')],'github.com/ryanwebber/gillian')
def argex(s):
 import json
 assert s.endswith(chr(10))
 return json.dumps(s[:-1]).replace('}',r'\u007d')+'\n'
