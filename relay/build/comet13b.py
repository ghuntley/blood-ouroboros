import re
def mutzerium(s):
    return ' '.join(('putchar '+str(ord(x))) if x in ['"',chr(96),'\n'] else 'print "'+x+'"' for x in re.split('(["\n'+chr(96)+'])',s) if x)+'\n'
wrap={'mutzerium':mutzerium}
labels={'mutzerium':['Mutzerium','PSTF rational arithmetic subset / CPython WASI']}
negative=('print former "str"','expected fraction')
def register(reg):
 reg('mutzerium','python',['-B','/tools/comet13b/mutzerium.py'],[
 ('print former 6/8 putchar 32 print latter 6/8','3 4'),
 ('print opposite "orbit"','tibro'),
 ('repeat 3 {print (swap 4 * 8) putchar 10}','2\n2\n2\n'),
 ('push 6 push 8 print stacktop pop print stacktop','86'),
 (mutzerium('x\n"y"\n'),'x\n"y"\n')
 ],'esolangs.org/w/index.php?title=Mutzerium&oldid=155439')
