import json
def encode(s):
 return '* <- (out) <- '+json.dumps(s)+'\n'
wrap={'monolog':encode}
labels={'monolog':['Monolog','String pipelines and variables / CPython WASI']}
negative='* <- (oops) <- "A"'
tests=[('x <- "Hello"\nx <- x <- " World!"\n* <- (outln) <- x','Hello World!\n'),('* <- (out) <- (double) <- (reversed) <- "abc"','cbacba'),('* <- (active) <- "2"\n* <- (out) <- (cuts) <- "xyz"','z'),(encode('a <- b"\n'),'a <- b"\n')]
def register(reg):
 reg('monolog','python',['-B','/tools/comet50b/monolog.py'],tests,'esolangs.org/w/index.php?title=Monolog&oldid=117677')
