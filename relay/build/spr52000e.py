D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def table(s):return s.translate({i:enc(chr(i)) for i in range(128)})
class Link(str):pass
def emit(s):
 assert s.isascii()
 o=Link(prefix+D.join(map(table,s.split(D)))+suffix);o.raw=s
 return o
def tags():
 pairs=dict(zip(alpha,'ghijklmnopqrstuvw'))
 return [*pairs.items()]+[(v,enc(c)) for c,v in pairs.items()]
prefix='#'+'='*88+'#'+'='*48
suffix='h'
def enc(c):
 i=ord(c)
 if i<48:return '#'+'='*i+'^'
 if i<88:return '%'+'='*(i-48)+'^'
 return '}%'+'='*(i-88)+'^{'
def parent(s):
 from collections import Counter
 a,b=s.raw.split(D)
 chars='ghijklmnoprstuvwxyABCDEFGHIJKLMNOPRSTUVW'
 m={c:c for c in alpha}
 m.update(dict(zip((k for k,_ in Counter(a+b).most_common() if k not in alpha),list(chars)+[':'+c for c in chars]+['-'+c for c in chars])))
 body=a.translate(str.maketrans(m))+D+b.translate(str.maketrans(m))
 for c,k in reversed(m.items()):body='strrep('+body+','+k+','+enc(c).replace('}','<').replace('{','>')+')'
 return 'main{output('+prefix+');output(strrep(strrep('+body+',<,chr(125)),>,chr(123)));output(h);}\n'
cases=[('#==%==^^','\x04\x02'),('#=#==}^^','\1\2'),('$1\n#==!0^h','\1'),(emit('Ab!\n'),'Ab!\n')]
bad=[b'^',b'#=x']

wrap={'aqop00':emit}
labels={'aqop00':['A Question of Protocol','Rotating stack of unary substacks / C WASI']}
def register(reg):
 reg('aqop00','spr52000e',[],cases,'esolangs.org/wiki/A_Question_of_Protocol')
