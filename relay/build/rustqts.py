from teamrustp import Generated
def emit(c):
 return 'chr x'+str(ord(c))+'\n'
def head(s):
 return ''.join('set x%d %d\n'%(i,i) for i in sorted(set(map(ord,s+'0123456789abcdefX'))))
def simply(s):
 return Generated(s,emit,head(s))
def qgo(item):
 s=item.target
 assert s.isascii() and '`' not in s
 expr=s.replace('"','`+string(34)+`')
 parts=','.join('`chr x`,s[i+'+str(i)+'],e' for i in range(32))
 return 'print(`'+head(s)+'`);s=`'+expr+'`;e=string(10);i=0;for i+32<=len(s) {print('+parts+');i=i+32};for i<len(s) {print(`chr x`,s[i],e);i++}'
wrap={'simply':simply,'qgo':qgo}
labels={'simply':['Simply Script','simply 0.4.0']}
def register(reg):
 reg('simply','rustqts',[],[('set a 35\nset b 7\nadd a b\nout b\n','42\n'),('set a 65\nchr a\nset b 33\nchr b\n','A!')],'github.com/ericwburden/simply')
from teamrustp import encoders
encoders['simply']=emit
