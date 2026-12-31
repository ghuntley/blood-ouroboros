def van(s):
 assert s.endswith('\n')
 return 'print "'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'";\n'
def tusl(s):
 return chr(96)+s.replace(chr(96),chr(96)+' type 96 emit '+chr(96))+chr(96)+' type\n'
wrap={'van':van,'tusl':tusl}
labels={'van':['Van','liufeigit/Van-lang'],'tusl':['TUSL','darius/tusl']}
def register(reg):
 reg('tusl','cmorjtusl',[],[(':sq {x} x x * ; ( 8 sq . cr )\n','64 \n'),('7 6 * . cr\n','42 \n'),(tusl('a"b\nc\\d'+chr(96)+'\n'),'a"b\nc\\d'+chr(96)+'\n')],'github.com/darius/tusl')
 reg('van','cmorjvan',[],[('x=5; print x*x;\n','25\n'),('print 7*6;\n','42\n'),(van('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/liufeigit/Van-lang')
