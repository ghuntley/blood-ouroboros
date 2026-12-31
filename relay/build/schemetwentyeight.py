import re
def trichotomy(s):
 assert s.isascii() and '\0' not in s
 data=' '.join(str(ord(p)) if p in '"\n\r' else '"'+p+'"' for p in re.split(r'(["\n\r])',s) if p)
 return 'loop\n%minus: -1\nloop: *ptr 0 done\n/print *ptr\nminus ptr\n/goto loop\ndone: /halt\n%ptr: ? '+data+' 0\n'
wrap={'trichotomy':trichotomy}
labels={'trichotomy':['Trichotomy','Scheme assembler / QuickJS VM']}
def register(reg):
 reg('trichotomy','qjs',['--std','--script','/tools/schemetwentyeight/trichotomy.js'],[
 ('start\n%a: 2\n%b: 44\nstart: a b\n/print b 2\n/halt','42'),
 ('start\n%val: 65\nstart: /call show\n/halt\nshow: /print val\n/ret','A'),
 ('start\n%a: 3\n%b: 0\nstart: /push a\n/pop b\n/print b 2\n/halt','3'),
 (trichotomy('hi"there\n'),'hi"there\n')],
 'github.com/McChuck05/Trichotomy')
