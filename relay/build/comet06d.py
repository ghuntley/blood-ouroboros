import json
def emit(s):
 return 'use STDIO.SLB\nlet namespace <- std;\nproc main start\nprint('+json.dumps(s,ensure_ascii=False)+');\nmain end\n'
wrap={'starpl':emit}
labels={'starpl':['StarPL','Independent typed main-procedure interpreter / QuickJS']}
def source(body):return 'use EVERYTHING.SLB\nlet namespace <- std;\nproc main start\n'+body+'\nmain end\n'
def register(reg):
 reg('starpl','qjs',['--std','--script','/tools/comet06d.js'],[
 (source('let const x: int <- 6;\nlet var y: int <- 7;\nprint(x*y);'),'42'),
 (source('let var sum: int <- 0;\nfor ((5..1..-1) -> i) {sum <- sum + i;}\nprint(sum);'),'15'),
 (source('let var i: int <- 0;\nwhile (i<4) (i <- i+1) {print(i);}'),'0123'),
 (source('let var x: bool <- true;\nif (x) {print("ok");} else {print("no");}'),'ok'),
 (emit('a\n"\\b\t'),'a\n"\\b\t')
 ],'esolangs.org/wiki/StarPL')
bad=[source(s).encode() for s in ('let const a: int <- 3; a <- 4;','let var a: int <- "oops";','print(y);')]
