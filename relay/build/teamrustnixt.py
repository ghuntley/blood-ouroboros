def nixt(s):
 assert s.endswith('\n')
 d=min(('"',"'"),key=s.count)
 other="'" if d=='"' else '"'
 sep=d+' '+other+d+other+' '+d
 return '(print '+d+s[:-1].replace(d,sep)+d+')\n'
wrap={'nixt':nixt}
labels={'nixt':['Nixt','Wafelack/nixt']}
def register(reg):
 reg('nixt','teamrustnixt',[],[('(print (* 6 7))','42\n'),('(let i 0) (while (< i 3) { (print i) (set i (+ i 1)) })','0\n1\n2\n'),('(const twice (func (n) { (ret (* 2 n)) })) (print (twice 9))','18\n'),(nixt('a"b\'c\\d\n世界\n'),'a"b\'c\\d\n世界\n')],'github.com/Wafelack/nixt')
