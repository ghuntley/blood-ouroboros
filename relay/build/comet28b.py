import json
def program(body):
    return 'use "stdio.h";\nuse "asmm.h";\nlink "libucrt.a";\n'+body+'eax = 0(uint); ex return; };\n'
def encode(s):
    assert '\x00' not in s
    return program('data Text[536870912] = '+json.dumps(s.replace('%','%%'),ensure_ascii=False)+'(str);\nstart { eax = &Text(uint); ex printf; ')
wrap={'asmm':encode}
labels={'asmm':['ASMM','Assembly Macros register and data subset / CPython WASI']}
tests=[
 (program('start { ebx = 60(uint); eax = ebx; eax + 5(uint); ex putchar; '),'A'),
 (program('data s[8] = "ABC"(str); start { eax = &s(uint); eax &>> 1(uint); ex puts; '),'BC\n'),
 (program('data fmt[9] = "%u!"(str); start { ebx = 40(uint); ebx + 2(uint); eax = &fmt(uint); ex printf; '),'42!'),
 (program('start { eax = 4294967295(uint); eax + 67(uint); ex putchar; '),'B'),
 (program('data str1[8] = "done"(str); start { eax = &str1(uint); ebx = eax; eax = ebx; ex printf; '),'done'),
 (encode('100% "x"\\\n'),'100% "x"\\\n')]
def register(reg):
    reg('asmm','python',['-B','/tools/comet28b/asmm.py'],tests,'esolangs.org/w/index.php?title=ASMM&oldid=192435')
bad=['start { ex unknown; };','data x[2]="abc"(str); start { };','start { eax = &bad(uint); };']
