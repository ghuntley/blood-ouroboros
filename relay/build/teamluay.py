import re
def nori(s):
 allowed=set("'\n\r()\";!")
 return ''.join('>'+str(ord(x))+'.' if x in allowed else ">'"+x+"'O" for x in re.split('(['+re.escape(''.join(sorted(allowed)))+'])',s) if x)+'\n'
def program(body):return 'PROGRAM Relay\nWHEN MANUAL\n'+body+'\nEND\n'
def sssl(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '\r' not in s
 return program('PRINT "'+s[:-1].replace('\\','\\\\').replace('"','\\"')+'"')
wrap={'noriio':nori,'sssl':sssl}
labels={'noriio':['nori.io','aquaslvt/nori.io'],'sssl':['SSSL','realstarkfr/SSSL-Community-Edition-CE-']}
def register(reg):
 for n,a,b,c in [
 ('noriio',('>6>7*O','42'),('>5:+o','10\n'),'a\'b"c\n'),
 ('sssl',(program('LET x = 6\nPRINT x * 7'),'42.0\n'),(program('PRINT TEXT.UPPER("test")'),'TEST\n'),'a "b"\\c\n')]:
  reg(n,'lua',['/tools/teamluay/'+n+'.lua'],[a,b,(wrap[n](c),c)],'github.com/'+labels[n][1])
