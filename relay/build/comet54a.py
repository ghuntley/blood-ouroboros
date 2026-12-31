def encode(s):
 assert s.endswith(' \n') and not s.endswith('  \n') and '\n' not in s[:-1]
 return 'say '+s[:-2]+'\nexit\n'
wrap={'funcraft':encode}
labels={'funcraft':['Fun Craft','Independent stack and JPX interpreter / CPython WASI']}
t='alpha  beta\\xyz \n'
controls=[('push @i 9\npush @i 2\nsub @i\npush @i 6\nmul @i\ntell @i pop','42\n'),('set jpx 65\npush @a jpx\ntell @a pop','A\n'),('push @i 1\nexecute if @i pop say yes\nset jpx 0\nexecute if jpx say no','yes \n'),(encode(t),t)]
negative='push @i 3\nswap @i'
def register(reg):
 reg('funcraft','python',['-B','/tools/comet54a/funcraft.py'],controls,'esolangs.org/w/index.php?title=Fun_Craft&oldid=103594')
