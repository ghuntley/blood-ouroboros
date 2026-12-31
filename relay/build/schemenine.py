import re
def tregs(s):
 t=re.sub(r'[\\/$\n\r]',lambda m:'\\'+{'\n':'n','\r':'r'}.get(m[0],m[0]),s)
 return '10 /^/'+t+'/\n'
wrap={'tregs':tregs}
labels={'tregs':['T-Regs','Local Scheme / QuickJS regex']}
def register(reg):
 reg('tregs','qjs',['--std','--script','/tools/schemenine/tregs.js'],[
 ('10 /.*/abc/\n30 /b/c/\n20 /a/b/\n','cbc'),
 ('10 /.*/hello 40/\n20 /(?<greeting>\\w+) (?<goto>\\d+)/${greeting}/\n30 /.*/$0 cruel/\n40 /.*/$0 world/\n','hello world'),
 ('1 /^/aBA/\n2 /a/x/ig\n','xBx')],
 'esolangs.org/wiki/T-Regs')
