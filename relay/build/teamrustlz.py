from json import dumps
def bennu(s):
 assert s.endswith('\n')
 s=s[:-1]
 return ''+dumps(s,ensure_ascii=False).replace("'",'\\u{27}')+'\n'
wrap={'bennu':bennu}
labels={'bennu':['Bennu (Faraweave)','tuncb/Faraweave']}
def register(reg):
 reg('bennu',"teamrustlz",[],[('sum[iota[5]]', '15\n'), ('"Hi"', 'Hi\n'), ('"a\\nb"', 'a\nb\n')],'github.com/tuncb/Faraweave')
