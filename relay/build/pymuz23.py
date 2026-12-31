from goteaml import line
def zeta(s):
 t=line(s)
 assert all(c not in t for c in '"\t\r\n') and not t.endswith('\\')
 return '(print "'+t+'")\n'
wrap={'zeta':zeta}
labels={'zeta':['Zeta','cdparks/zeta']}
def register(reg):
 reg('zeta','python',['-B','/tools/pymuz23/zeta.py'],[('(print (* 6 7))\n','42\n'),('(print (reverse (range 1 4)))\n','(4 3 2 1)\n'),(zeta('abc\\b\n'),'abc\\b\n')],'github.com/cdparks/zeta')
def wc_zeta(s):
 from pymuz19 import whichcraft
 q=whichcraft(s)
 assert q.startswith("SCROLL REVELATION '")
 return q.replace('"',r'\x22')
