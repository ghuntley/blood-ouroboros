import collections,string
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Code(str):pass
def token(n):return '089'+format(n,'03o')+'189789'
tab={i:token(i) for i in range(128)}
def dyn(s,k):
 data=s.translate(tab)
 return data if k=='stjck14' else data.translate(spaced)
spaced={ord(c):c+'\t' for c in string.digits}
head='9'+'_'*8+'9'+'_'*8+'>'+'_'*29+'<'*10+'_'*6+'@'
def driver(p):
 q=Code(head+'\n\n'+D.join(x.translate(tab) for x in p.raw.split(D))+'@\n')
 q.raw=p.raw
 return q
def emit(s):
 assert s.isascii()
 p=Code(D.join(t.translate(tab).translate(spaced) for t in s.split(D)));p.raw=s
 return p
def host(p):
 raw=p.raw
 freq=collections.Counter(raw.replace(D,'')+A)
 chars=[x for x in string.ascii_lowercase if x not in A]
 keys=chars[:-5]+[a+b for a in chars[-5:] for b in chars[:-5]]
 mp=dict(zip((c for c,n in freq.most_common()),keys))
 text=D.join(t.translate(str.maketrans(mp)) for t in raw.split(D))
 rules=[(c,mp[c]) for c in A]+[(mp[c],tab[ord(c)]) for c in reversed(mp)]
 return 'let x: String = "'+text+'"\n'+''.join('x = replace(x,"'+a+'","'+b+'")\n' for a,b in rules)+'print("'+head+'\\n\\n" + x + "@")\n'
wrap={'epost14':emit,'stjck14':driver}
prior={'kraftplus':host}
names={'stjck14':'Stjck','epost14':'EsoPost'}
ids={'stjck14':181508,'epost14':67189}
labels={'stjck14':['Stjck','Instruction pointer and data stack machine / C WASI'],'epost14':['EsoPost','Stack and dictionary evaluator with octal byte output / CPython WASI']}
bad={'stjck14':'<','epost14':'189'}
def register(reg):
 reg('epost14','python',['-B','/tools/sky58014b/epost14.py'],[('089101189789','A'),('01489789789','01'),('353893289789','5'),('0890891011897818989','A')],'esolangs.org/wiki/EsoPost?oldid=67189')
 reg('stjck14','sky58014b',[],[('2@1<','\1'),('3_@2_<','\2'),('1>'+'_'*62+'@<'+'\n\nA@','A\1')],'esolangs.org/wiki/Stjck?oldid=181508')
