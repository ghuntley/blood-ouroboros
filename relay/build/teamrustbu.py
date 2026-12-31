import sendstuff, teamrustp
from goteamd import clean
def send(s):
 t=str.__new__(teamrustp.Generated,sendstuff.send(s)+'\n')
 t.target=s
 return t
def vtl(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 t=str.__new__(teamrustp.Generated,'?="'+s[:-1]+'"')
 t.target=s.target
 return t
def expr(s):
 a,b=sendstuff.expr(s).split('};',1)
 return a+'};'+clean('?="')+'+'+b+'+'+clean('"')
teamrustp.encoders['vtl']=sendstuff.ref
wrap=dict(vtl=vtl,sendstuff=send,expr=expr)
labels={'vtl':['VTL-2','vtl-rs']}
def register(reg):
 reg('vtl','teamrustbu',[],[('A=6\n?=A*7','42\n'),('?="Hi"','Hi\n')],'codeberg.org/spezifisch/vtl-rs')
