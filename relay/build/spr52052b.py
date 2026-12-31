def honey52(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 d=next(ch for ch in '~@!#^{}[]|;:/\\%?' if ch not in s)
 return 'out:'+d+s[:-1]+d+'\n'
wrap={'honey52':honey52}
labels={'honey52':['Text Executive Programming Language','Honeywell TEX expressions, numeric tests and terminal output / CPython WASI']}
controls=[('a=6\nb=7\nout:a*b','42\n'),('x="A"\ny=/B/\nout:x,/ /,y','A B\n'),('a=3\nif a:gt:2 out:"yes"\nif a:eq:1 out:"no"','yes\n'),('out:~1,2~','1,2\n')]
negative='out:undefined'
def register(reg):reg('honey52','python',['-B','/tools/spr52052b/run.py'],controls,'www.seomastering.com/wiki/Text_Executive_Programming_Language')
