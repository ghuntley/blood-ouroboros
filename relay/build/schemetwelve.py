import re
def kipple(s):
 assert s.isascii()
 return ' '.join(str(ord(p))+'>o' if p in '"\n\r' else '"'+p+'">o' for p in reversed(re.split(r'(["\n\r])',s)) if p)+'\n'
wrap={'kipple':kipple}
labels={'kipple':['Kipple','Local Scheme / BiwaScheme']}
def register(reg):
 reg('kipple','qjs',['--std','--script','/tools/schemetwelve/kipple.js'],[
 ('"Hello World!">o','Hello World!'),('42>@ (@>o)','42'),
 ('70>a a-5 a>o','A'),('65>a 66>a (a>o)','AB'),('0>a a? (a>o) 97>o','a')],
 'esolangs.org/wiki/Kipple')
