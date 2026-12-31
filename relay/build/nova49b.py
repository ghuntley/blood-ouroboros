from json import dumps
def phantom(s):
    assert s.endswith('\n')
    return 'let const message (String) <- '+dumps(s[:-1],ensure_ascii=False)+';\nprint(message);\n'
wrap={'phantompl':phantom}
labels={'phantompl':['PhantomPL','PSTF / original scalar interpreter, Python WASI']}
controls=[
('let n (Int) <- 1; for i in interval(1,5,1,true,true) do n <- n * i; end print(n);','120\n'),
('let x <- 3; while (x>0) print(x); x <- x - 1; endwhile','3\n2\n1\n'),
('let s <- -"pots"; print((s="stop") ? s : "fail");','stop\n'),
('print(2 ^ 3 ^ 2);','512\n'),
(phantom('hello "quoted"\nworld\n'),'hello "quoted"\nworld\n')]
negative='let const a <- 8; a <- 4; print(a);'
def register(reg):
    reg('phantompl','python',['-B','/tools/nova49b/run.py'],controls,'esolangs.org/w/index.php?title=PhantomPL&oldid=188151')
