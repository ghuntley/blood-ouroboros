import re
def foo(s):
 assert s.isascii() and '\0' not in s
 return ''.join('$c'+str(ord(t)) if t in '"\n\r' else '"'+t+'"' for t in re.split('(["\n\r])',s) if t)
wrap={'foo':foo}
labels={'foo':['Foo','Scheme tape and stack interpreter (Feky)']}
def register(reg):
 reg('foo','qjs',['--std','--script','/tools/schemefortyseven/foo.js'],[
 ('&256*2$i','512'),
 ('&4>&1<(0@-1>*<)>$i','24'),
 ('&65535+1$i','0'),
 ('@7&6*$i','42'),
 ('&3(0$i-1)$c33','321!'),
 (foo('hi"there\n'),'hi"there\n')],
 'github.com/TryItOnline/Foo')
