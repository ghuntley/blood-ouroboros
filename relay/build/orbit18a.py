import json
def source(s):
    return 'VAR text STR\nSET text '+json.dumps(s,ensure_ascii=False)+'\nOUT text\nHLT\n'
labels={'dan':['Dan','PSTF Dan / Python WASI']}
wrap={'dan':source}
def register(reg):
    reg('dan','python',['-B','/tools/orbit18a/main.py'],[
    ('VAR n INT\nSET n 4\nloop:\nOUT n\nDEC n\nJNZ n loop\nHLT\n','4321'),
    ('VAR x BOOL\nSET x 0\nJZR x pass\nOUT x\npass:\nDEL x\nVAR x INT\nSET x 41\nINC x\nOUT x','42'),
    ('VAR s STR\nSET s "abc\\x21"\nJMP ok\nOUT s\nok:\nOUT s','abc!'),
    (source('a"b\\c\n'),'a"b\\c\n')],'esolangs.org/w/index.php?title=Dan&oldid=164441')
import re
def voclex_source(s):
    terms=[]
    for x in re.split(r'([(){}";,$\\\s])',s):
        if not x: continue
        atom='chr('+str(ord(x))+')' if x.isspace() or x in '(){}";,$\\' else x
        terms.append('output('+atom+');')
    return 'main{'+''.join(terms)+'}\n'
wrap['voclex']=voclex_source
