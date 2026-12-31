def mai(s):
 assert s.endswith('\n') and '"' not in s
 return 'print "'+s[:-1]+'"\n'
wrap={'mai':mai}
labels={'mai':['mai','Independent Mai subset / QuickJS']}
def register(reg):
 reg('mai','qjs',['--std','--script','/tools/worldmai.js'],[('msg = "Hello World!"\nprint msg\n','Hello World!\n'),('a=6 { b=7 a=a*b } print a\n','42\n'),('i=1 while(i<=5){print i i=i+1}\n','1\n2\n3\n4\n5\n'),('for(i=0;i<4;i=i+1){if(i>1) print i}\n','2\n3\n'),('i=0 do {print i i=i+1} while(i<2)\n','0\n1\n')],'github.com/nemoload/Mai')
