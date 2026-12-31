import re
def tuff(s):
 assert s.endswith('\n')
 args=['"'+re.sub(r'["\r\n]', '%c',s[:-1].replace('%','%%'))+'"']
 args.extend(str(ord(c)) for c in s[:-1] if c in '"\r\n')
 return 'printf('+','.join(args)+');\n'
wrap={'tuffseal':tuff}
labels={'tuffseal':['TuffSeal','TuffSeal/TuffSeal']}
def register(reg):
 reg('tuffseal','lua',['/tools/teamluaaa/tuffseal.lua'],[('let x = 6; print(x * 7);','42\n'),('const y = 7; print(y + 4);','11\n'),(tuff('a "b" %\nc\n'),'a "b" %\nc\n')],'github.com/TuffSeal/TuffSeal')
