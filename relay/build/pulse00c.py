import json
def emit(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'dragonlang':emit}
labels={'dragonlang':['DragonLang','PSTF DragonLang scalar control and Documents / CPython WASI']}
bad=[b'let x = 3;',b'while true:',b'print(bad)']
collatz='''let x <- 3;
while x != 1:
    if x.odd() = true:
        print(f"3*{x}+1={x*3+1}");
        x <- x*3+1;
    else:
        x <- x/2;
print(x);'''
def register(reg):
 reg('dragonlang','python',['-B','/tools/pulse00c/dragon.py'],[
 (collatz,'3*3+1=10\n3*5+1=16\n1\n'),
 ('let x <- 0;\nfor i in range(1, 7, 2):\n    x <- x + i;\nprint(x);','9\n'),
 ('let m <- "yes";\nif true:\n    print(m);','yes\n'),
 ('let t <- 6;\nprint(f"answer {t*7}");','answer 42\n'),
 (emit('a"b\\c\n'),'a"b\\c\n')],'esolangs.org/wiki/DragonLang/Document')
