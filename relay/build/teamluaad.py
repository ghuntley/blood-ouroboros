from teamluav import art as ordinary
D='__INSERT_TABLE__'
class Encoded(str):pass
def encode(t):return ''.join(str(c)+' ' for c in t.encode())
def fallacy(s):
 assert s.endswith('\n')
 x=Encoded('startscr out '+D.join(map(encode,s[:-1].split(D)))+'ascii end endscr\n')
 x.source=s
 return x
def art(s):
 if not isinstance(s,Encoded):return ordinary(s)
 body=ordinary(s.source)
 return 'func code(c){return string.format("%d ",string.byte(c));} '+body.replace('print(x);','var body = string.gsub(x,".",code); print(string.format("startscr out %sascii end endscr",body));')
wrap={'fallacy':fallacy}
labels={'fallacy':['Fallacy','a200tehair/Fallacy']}
def register(reg):
 reg('fallacy','lua',['/tools/teamluaad/fallacy.lua'],[('startscr def n init n 6 addvar n 36 out n end endscr\n','42\n'),('startscr out 65 66 ascii end endscr\n','AB\n'),(fallacy('ab\n'),'ab\n')],'github.com/a200tehair/Fallacy')
