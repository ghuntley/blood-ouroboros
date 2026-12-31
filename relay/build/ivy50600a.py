import re
D='__INSERT_TABLE__'
def emit(s):
    src=['define i=0','define n=0','define c$=""']
    name=0
    for x in re.split(r'((?:INS .\n|__INSERT_TABLE__)+)',s):
        if not x:continue
        if x.startswith(('INS ',D)):
            t=re.sub('INS (.)\n',r'\1',x)
            name+=1
            v='data%d$'%name
            src.extend(['define '+v+'="'+t+'"','LET i=0','length n,'+v,'do','CUT i,1,c$,'+v,'PRINT "INS "'+chr(92),'PRINT c$','CHR 10','+1 i','LOOP i<n'])
        else:src.extend('PRINT "'+ln+'"' for ln in x.splitlines())
    return '\n'.join(src+['end',''])
cases=[('define i=3\nDO\nPRINT i\n-1 i\nLOOP i>0\nEND','3\n2\n1\n'),('define name$=" Abc "\nTRIM name$\nUPPER name$\nPRINT name$\nEND','ABC'),('define x=3*4+2\nPRINT x\nEND','14\n'),(emit('INS A\nINS B\n'),'INS A\nINS B\n')]
bad=[b'PRINT 5',b'define a=0\ndefine a=1\nEND']

wrap={'ftcbasic':emit}
labels={'ftcbasic':['FTCBASIC','FTCBASIC typed variables, strings and DO loop subset / CPython WASI']}
def register(reg):
    reg('ftcbasic','python',['-B','/tools/ivy50600a/main.py'],cases,'rosettacode.org/wiki/Category:FTCBASIC')
