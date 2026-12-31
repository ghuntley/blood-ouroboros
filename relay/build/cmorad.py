def toi(s):
 t=s.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')
 return "print '"+t+"'\n"
wrap={'toi':toi}
labels={'toi':['TOI','mtmiron/toi']}
def register(reg):
 reg('toi','cmoradtoi',[],[('puts 6 * 7\n','42\n'),('puts 5 + 3\n','8\n'),(toi("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/mtmiron/toi')
