import re
def emit(s):
    assert s.isascii()
    memory={'"':0,'\n':2,'\r':4}
    rows=['let ram%d=1 ; let ram%d=%d ;'%(addr,addr+1,ord(c)) for c,addr in memory.items() if c in s]
    args=['$ram'+str(memory[part]) if part in memory else '"'+part+'"' for part in re.findall(r'[^"\r\n]+|["\r\n]',s)]
    return ' '.join(rows+['write '+', '.join(args)+' ;'])+'\n'
wrap={'keystar':emit}
labels={'keystar':['KeyStar','Local KeyStar memory and control-flow interpreter / CPython WASI']}
def register(reg):
    reg('keystar','python',['-B','/tools/comet18b/run.py'],[
        ('let x=10 ; let [x]=11 ; write x ; write [x] ;','1011'),
        ('#alias n=0 ; zero n ; loop until n == 4: write n ; inc n ; :end ;','0123'),
        ('let a=5 ; math a * 6 ; temptovar x ; if x >= 30: write x ; :end ;','30'),
        ('let x=32767 ; inc x ; write x ;','-32768'),
        ('def run: math x + 2 ; temptovar x ; :end ; let x=5 ; call run ; call run ; write x ;','9'),
        (emit('hi; "x" \\\n2'),'hi; "x" \\\n2')],'esolangs.org/w/index.php?title=KeyStar&oldid=208064')
