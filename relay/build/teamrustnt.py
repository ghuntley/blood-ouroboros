def evil(s):
 assert s.endswith('\n') and ' '.join(s.split())+'\n'==s and not any(c in s for c in '";')
 return 'push "'+s[:-1]+'" print\n'
wrap={'evilstack':evil}
labels={'evilstack':['EvilStack','thecodeheist/evilstack-lang (core subset)']}
def register(reg):
 reg('evilstack','teamrustnt',[],[('push "Hello" print\n','Hello\n'),('push 6 push 7 mul print\n','42\n'),('push 10 push 4 sub print\n','6\n'),('push "a" push "b" add print\n','ab\n')],'github.com/thecodeheist/evilstack-lang')
def mevento(s):
 import json
 assert s.endswith('\n')
 text=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"',r'\u0022').replace("'",r'\u0027').replace(';',r'\u003b').replace(' ',r'\u0020')
 return "log('"+text+"')\n"
