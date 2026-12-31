import teamrustn
def stisp(s):
 t=str.__new__(teamrustn.Tape,teamrustn.stisp(s)+'\n')
 t.target=s.target
 return t
def phoenix(s):
 assert s.endswith('\n') and '"' not in s
 t=str.__new__(teamrustn.Tape,'print "'+s[:-1]+'";')
 t.target=s.target
 return t
def tengo(s):
 return 'fmt:=import("fmt");fmt.print(`print "`);'+teamrustn.tengo(s).split(';',1)[1]+';fmt.print(`";`)'
wrap={'phoenix':phoenix,'stisp':stisp,'tengo':tengo}
labels={'phoenix':['Phoenix','phoenix-lang']}
def register(reg):
 reg('phoenix','teamrustbo',['phoenix'],[('print "Hi".len();','2\n'),('print "abc" + "xyz";','abcxyz\n')],'github.com/TomtheCoder2/phoenix')
