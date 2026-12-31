import json
def bunnybell(s):
 assert s.isascii()
 return 'func @main\nout '+json.dumps(s).replace('#',r'\#')+'\nreturn\n'
wrap={'bunnybell':bunnybell}
labels={'bunnybell':['BunnyBell','BunnyBell 1.2 typed function subset / CPython WASI']}
negative=('func @main\nint @a "bad"\nreturn','type mismatch')
def register(reg):
 reg('bunnybell','python',['-B','/tools/pulse13c/bunnybell.py'],[
 ('func @main\nint @i 0\nlabel @loop\ngive &i 1\nout &i\nbleq &i 2 loop\nreturn','123'),
 ('func @foo (:int @a)\ngive &a 1\nout &a\nreturn\nfunc @foo (:string @a)\nout &a\nreturn\nfunc @main\nfoo "x"\nfoo 4\nreturn','x5'),
 ('func @main\nstring @s "data"\nout &s[2]\nreturn','t'),
 (bunnybell('Hello "World" #1\n'),'Hello "World" #1\n')
 ],'esolangs.org/w/index.php?title=BunnyBell&oldid=204100')
