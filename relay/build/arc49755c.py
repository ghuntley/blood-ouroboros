D='__INSERT_TABLE__'
def encode(s):
 s=s.replace(' ','_').replace('\n','/')
 return '$'.join(s)+'$' if s else ''
def emit(s):return D.join(map(encode,s.split(D)))
wrap={'solus':emit}
labels={'solus':['Solus','Single character storage, modes, labels and movement / CPython WASI']}
negative='A^'
def register(reg):
 reg('solus','python',['-B','/tools/arc49755c/main.py'],[
 ('1~!a$!~','a'),('0~!a$!~b$$','bb'),('a$>c$|b$/$', 'ab\n'),('H$e$l$$o$,$_$w$o$r$l$d$!$','Hello, world!')],'esolangs.org/wiki/Solus')
