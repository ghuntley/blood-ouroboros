def bang(s):
 assert s.endswith('\n') and '$'+'{' not in s
 sep = " + " + chr(34) + "'" + chr(34) + " + "
 return 'print(' + sep.join("'"+x+"'" for x in s[:-1].split("'")) + ')\n'
wrap={'bang':bang}
labels={'bang':['Bang','brownben/bang2']}
def register(reg):
 reg('bang','teamrustgr',[],[('let f = (x) => x * 7\nprint(f(6))','42\n'),('print("x${1+2}")','x3\n'),('print("a" + "b")','ab\n')],'github.com/brownben/bang2')
