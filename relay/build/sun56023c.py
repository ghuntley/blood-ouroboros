D='__INSERT_TABLE__'
class Source(str):pass
def table(s):return s.translate({i:'='+chr(i)+'!_' for i in range(128)})
def encode(s):
 assert s and s.isascii() and '\n' not in s and not s.endswith(D)
 p=Source('V'+D.join(table(x) for x in s[:-1].split(D))+'='+s[-1]+'.');p.raw=s
 return p
controls=[('V=B-!_=C.','AC'),('V=At+!_=!.','B!'),('Att+!V=..','2.'),('V=A=Bt+!_=Z.','CZ')]
bad='V+'
# registered
wrap={'unvague23':encode}
labels={'unvague23':['Unvague','Unvague A and V modes, immediate pushes, numeric and character stacks, arithmetic, NAND and terminal character subset / CPython WASI']}
def register(reg):reg('unvague23',"python",["-B","/tools/sun56023c.py"],controls,'esolangs.org/w/index.php?title=Unvague&oldid=156209')
