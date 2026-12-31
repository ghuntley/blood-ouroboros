def baytun(s):
 assert s.endswith('\n')
 literal=s[:-1].encode('unicode_escape').decode('ascii')
 for ch in "'\" (){}":
  literal=literal.replace(ch,'\\x%02x'%ord(ch))
 return "compute '"+literal+"'\nreveal _\n"

def barebones(s):
 assert s.endswith('\n') and '"' not in s
 return 'print "'+s[:-1]+'";\n'

wrap={'barebones':barebones,'baytun':baytun}
labels={'barebones':['Barebones','thomasleese/barebones'],'baytun':['Baytun','CengizzKara/Baytun']}
def register(reg):
 for n,tests in {
 'barebones':[('clear a; incr a; print a;','1\n'), ('init x 6; print x * 7;','42\n'),(barebones('abc\ndef\n'),'abc\ndef\n')],
 'baytun':[('seto a = 7\ncompute a * 6\nreveal _','42\n'),('stacko x = [1,2]\ntakeo x\nreveal _','2\n'),(baytun('a "b\'c\\d\nx()\n'),'a "b\'c\\d\nx()\n')]}.items():
  reg(n,'python',['-B','/tools/pyad33/run.py',n],tests,'github.com/'+labels[n][1])
