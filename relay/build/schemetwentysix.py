import re
def vfl(s):
 return ' '.join('0"'+x.replace('\\','\\\\').replace('"','\\"')+'"' if x.isascii() else ' '.join(str(c)+' 0.' for c in x.encode()) for x in re.split(r'([^\x00-\x7f]+)',s) if x)
wrap={'vfl':vfl}
labels={'vfl':['vfl','Local Scheme / BiwaScheme']}
def register(reg):
 reg('vfl','qjs',['--std','--script','/tools/schemetwentysix/vfl.js'],[
 ('1 2 3@1.1.1.','132'),('65536 65536*1.','0'),('6 3&1.','2'),
 ('6 7*1.','42'),('{2*}b:21b;!1.','42'),('3a:[a;1.a;1-a:a;0=(^)]','321'),
 ('0"hello"k0.','hello\n'),('4 7<$(0"yes")~(0"no")','yes')],
 'esolangs.org/wiki/Vfl')
