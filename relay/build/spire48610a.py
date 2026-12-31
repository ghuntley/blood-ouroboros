from json import dumps as quote
def gaml(s):
 return 'model Emit\nglobal {\ninit {\nwrite '+quote(s)+' end: "";\n}\n}\n'
def hsq(s):
 return 'int printf(char *s);\nint main(){\nprintf("%s",'+quote(s)+');\nreturn 0;\n}\n'
def sac(s):
 return 'use StdIO : all;\nuse Array : all;\nint main(){\nprintf("%s",'+quote(s)+');\nreturn 0;\n}\n'
def tungsten(s):
 assert s.endswith('\n')
 return '<< '+quote(s[:-1]).replace('[',r'\u005b')+'\n'
def why(s):
 assert s.endswith('\n')
 return 'print '+quote(s[:-1])+' because I told you to.\n'
def minaac(s):
 assert '\r' not in s and ' }}} ' not in s
 return 'buf 0x1 out\n'+'mov 10 0x1\n'.join('put {{{ '+x+' }}} 0x1\n' if x else '' for x in s.split('\n'))+'mov 13 0x1\n'
wrap={'sac':sac,'hsq':hsq,'gaml':gaml,'minaac':minaac,'why3':why,'tungsten':tungsten}
info={
 'gaml':('GAML','typed globals, init and write','gama-platform.org/wiki/Statements#write',[
 ('model M\nglobal {\nint x <- 5;\ninit {\nx <- x + 2;\nwrite x * 6;\n}\n}','42\n'),
 ('model M\nglobal {\ninit {\nstring s <- "one";\nwrite s end: "/";\nwrite "two";\n}\n}','one/two\n')]),
 'sac':('SAC','Single Assignment C array reductions and scalar broadcasting','sac-home.org/_media/docs:tutorial.pdf',[
 ('use StdIO : all;\nuse Array : all;\nint main(){\nv=[1,2,3];\nprintf("%d",sum(v+2));\nreturn 0;\n}','12'),
 ('use StdIO : all;\nuse Array : all;\nint main(){\nprintf("product=%d",prod([2,3,7]));\nreturn 0;\n}','product=42')]),
 'hsq':('Higher Subleq','HSQ integer arithmetic, ASCII output operator and printf','esolangs.org/wiki/Higher_Subleq',[
 ('int main(){\nint x=5;\n__out x*13;\n__out x+62;\nreturn 0;\n}','AC'),
 ('int printf(char *s);\nint main(){\nint y=10;\ny=y+4;\nprintf("%d",3*y);\nreturn 0;\n}','42')]),
 'tungsten':('Tungsten','bindings, arithmetic and relative percentage adjustments','github.com/tungsten-lang/tungsten',[
 ('x = 400\n<< x - 15%\n','340\n'),('cost = 20\n<< cost + 10%\n<< 7 * 6\n','22\n42\n')]),
 'why3':('Why? Why? Why?','Gullible personality, reasons and guarded output','esolangs.org/wiki/Why%3F_Why%3F_Why%3F',[
 ('print "skip" because you are a human.\nprint "shown" unless you are a human.','shown\n'),
 ('print "one" because I told you to.\nprint "two" unless I told you to.\nprint "three" because I told you to.','one\nthree\n')]),
 'minaac':('Minaac','numeric cells, jumps and output buffer','esolangs.org/wiki/Minaac',[
 ('buf 0x1 out\nmov 65 0x2\nlbl start\nmov 0x2 0x1\nadd 1 0x2\njlt 0x2 68 start\nmov 13 0x1','ABC'),
 ('buf 0x1 out\nmov 12 0x2\nmul 6 0x2\nmov 0x2 0x1\nput {{{ i! }}} 0x1\nmov 13 0x1','Hi!')])}
labels={k:[a,'Independent '+b+' subset / CPython WASI'] for k,(a,b,_,_) in info.items()}
negative='?bad'
def register(reg):
 for k,(n,b,ref,t) in info.items():reg(k,'python',['-B','/tools/spire48610a/run.py',k],t+[(wrap[k]('abc "Q" [12]\\test\n'),'abc "Q" [12]\\test\n')],ref)
