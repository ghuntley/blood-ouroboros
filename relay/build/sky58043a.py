D='__INSERT_TABLE__'
def fpi(s):
 assert not any(c in s for c in '\n,:')
 return ':state=0:fpgcrawtext='+s
def rewrite(s):
 assert '\n' not in s and '$' not in s
 return '$-'+s+'\n$'
wrap={'fpi43':fpi,'lrs43':rewrite}
labels={'fpi43':['FPI','FPS Creator rules, state and FPGC raw text HUD / CPython WASI'],'lrs43':["Let's Rewrite String!",'Conditional string substitution with label transfers and printing / CPython WASI']}
refs={'fpi43':'forum.game-guru.com/attachment/12067#page=21','lrs43':'esolangs.org/w/index.php?title=Let%27s_Rewrite_String!&oldid=109039'}
tests={'fpi43':[(':state=0:state=3\n:state=3:fpgcrawtext=OK','OK'),(':state=4:fpgcrawtext=no\n:state=0:fpgcrawtext=yes','yes'),(':state=0:state=1\n:state=1:state=2\n:state=2:fpgcrawtext=next','next'),(':state=0:state=4\n:state=1:fpgcrawtext=missing','')],
'lrs43':[('$=abc\n$\nb-hi\nb','hi'),('z-no\nz\n$-a\n$\na-b\na','ab'),('$=xx\n$\nx\nx-y','yy'),('$=xx\n$\nq-b\nq','')]}
bad={'lrs43':'$\n$=$','fpi43':':state=0:unregistered=20'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/sky58043a/main.py',k]+(['$'] if k=='lrs43' else []),tests[k],refs[k])
