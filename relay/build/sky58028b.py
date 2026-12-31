def make(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and not s.startswith(('!','='))
 return '!'+s
wrap={'braintangle28':make}
labels={'braintangle28':['BrainTangle','Tangle operations, comparisons, console lines / Python WASI']}
bad={'braintangle28':'unknown'}
def register(reg):
 reg('braintangle28','python',['-B','/tools/sky58028b.py','braintangle28','a'],[('?\n++\n!','aa\n'),('?\n==a\n!a found!\n!=a\n!not a','a found!\n'),('?\n++\n++\n--\n!!\n>>\n<<\n!','aaa\n'),('?\n--\n!=a\n!empty','empty\n')],'esolangs.org/w/index.php?title=BrainTangle&oldid=139342')
