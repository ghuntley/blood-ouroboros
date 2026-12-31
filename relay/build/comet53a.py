def capi(s):
 return "decl text <- `"+s.replace('\\','\\\\').replace('`',r'\p').replace("'",r'\q').replace('\n',r'\n')+"'; print text, end <- `';\n"
wrap={'capi':capi}
labels={'capi':['CAPI','Independent CAPI expression and control subset / Python WASI']}
negative="decl a <- 3; a <-; print a;"
def register(reg):
 reg('capi','python',['-B','/tools/comet53a/run.py'],[('decl x <- 2; print x ^ 5, x ^ 3;','32,8\n'),('decl i <- 0; while i < 4 {print i, end <- `\'; i <- i + 1;}','0123'),('if 6*7 = 42 { print 3/4; }','3/4\n'),(capi("a'b`c\\n\n"),"a'b`c\\n\n")],'esolangs.org/w/index.php?title=CAPI&oldid=158410')
