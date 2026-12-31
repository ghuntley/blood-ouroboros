from json import dumps
def body(code):
 return 'target byteorder little;\nimport puts, putchar; export main;\nforeign "C" main(bits32 argc, "address" bits32 argv) {\n'+code+'\nforeign "C" return(0);\n}\n'
def emit(s):
 assert s.endswith('\n') and s.isascii() and '\0' not in s
 return body('foreign "C" puts("address" msg);')+'section "data" { msg: bits8[] '+dumps(s[:-1])[:-1]+'\\0"; }\n'
labels={'cmm28':['C--','Standalone C-- word expressions and external calls / CPython WASI']}
wrap={'cmm28':emit}
payload='word "hello"\nhi\n'
bad=[body('foreign "C" putchar(missing);')]
def register(reg):
 reg('cmm28','python',['-B','/tools/spire48628f.py'],[
 (body('bits32 v; v = 6 * 7; foreign "C" putchar(v);'),'*'),
 (body('bits32 i; i = 64; i = i + 1; foreign "C" putchar(i);'),'A'),
 (body('foreign "C" putchar(67); foreign "C" putchar(33);'),'C!'),
 (emit(payload),payload)],'www.cs.tufts.edu/~nr/c--/extern/man2.pdf')
