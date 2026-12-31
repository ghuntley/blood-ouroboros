def jkl(s):
 assert s.isascii() and s.startswith('"') and s.endswith('"\n') and '"' not in s[1:-2]
 return 'print '+s[:-1]+';\n'
wrap={'jkl':jkl}
labels={'jkl':['JKL','jkl-lang 0.1.51']}
def register(reg):
 reg('jkl','teamrustjkl',[],[('print ^6 + 6;','42\n'), ('print ^^3;','27\n'), ('fn double(x){ return x * 2; } print 21 |> double;','42\n'), ('print "hi";','"hi"\n')],'github.com/418e/JKL')
def thingscript(s):
 assert s.startswith('print "') and s.endswith('";\n') and '"' not in s[7:-3]
 return 'out := import("fmt"); out.printf("print %c%s%c;%c",34,"'+s[7:-3]+'",34,10)\n'
