def literate(s):
 from atlas54a import litescript
 body=litescript(s).replace('$',r'\u0024').replace('{*',r'\u007b*')
 return '~$'+body+'$\n'
def quyl52(s):
 assert s.startswith('~$') and s.endswith('$\n') and '$' not in s[2:-2] and '{*' not in s
 x,y=s[2:-2].split('\n',1)
 return '&~$'+x+'\n$&~$'+y+'$&\n'
wrap={'quyl52':quyl52}
labels={'quyl52':['Quylthulg','Panfix expressions, finite lists and recursive foreach / CPython WASI']}
controls=[('*+1+2+*3*','9\n'),('&~$The shoes are $&&~~&~$9.99 a pair.$&&','~"The shoes are $9.99 a pair."\n'),('-foreach $x$ = [2, 3, 4] with $a$ = 1 be *$a$*$x$* else be null-1-','23\n'),('foreach $n$ = [1,[2,3],4] with $k$ = 0 be +$k$+$n$+ else be abort','10\n')]
negative='+1+3*'
def register(reg):reg('quyl52','python',['-B','/tools/arc53852e/run.py'],controls,'github.com/catseye/Quylthulg')
