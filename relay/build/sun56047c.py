import ivy50629a as ivy
def lack(s):
 assert s.first=='1:' and s.last=='OUT'
 a='L1 P N L58 P . L';b=' P N L79 P . L85 P . L84 P .'
 return ivy.stage(s.base,a,b,a+s[2:-3]+b)
wrap={'lacksun47':lack}
labels={'lacksun47':['Lack','Version 2 cell, remember and indexed dispatch subset / CPython WASI']}
negative='Lz P N'
def register(reg):
 reg('lacksun47','python',['-B','/tools/sun56047c/lack.py'],[('L40 P + + N','42'),('L65 P > L66 P . < .','BA'),('L3 P + !3 N','5'),('L12 P A > P - N','11')],'esolangs.org/w/index.php?oldid=183881')
