import re
def emit(s):
 assert s.isascii()
 def enc(t):
  if t[0]=='"' or ord(t[0])<32:return ' '+str(ord(t))
  return '"'+t+'"'
 return '$='+'&'.join(map(enc,re.findall(r'[^"\x00-\x1f]+|["\x00-\x1f]',s)))+'.'
wrap={'imapl06':emit}
labels={'imapl06':['Imapl','Immutable byte array equations and conditional skips / QuickJS']}
def register(reg):
 reg('imapl06','qjs',['--std','--script','/tools/arc49706e.js'],[
 ('A=60+5!B=A*3.$=B&"?!".','AAA?!'),
 ('N=1.N=2?M= 65.M= 66.$=M.','B'),
 ('a= 72 105.$=a& 10.','Hi\n'),
 ('A="hi".A="hi"!$=A&A.','hihi')
 ],'esolangs.org/wiki/Imapl')
bad=[b'N=1.N=2.$= 65.',b'$= 256.',b'$=undefined.']
