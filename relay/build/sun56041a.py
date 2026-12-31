from collections import Counter
D='__INSERT_TABLE__'
digits='0123456789abcdefX'
class Source(str):pass
def symval(c):
 return '#_' + ''.join('%'+'_'*(v=='1') for v in bin(ord(c))[3:])+'.' if ord(c) else '#.'
def sym(s):
 x=Source(D.join(t.translate({ord(c):symval(c) for c in set(t)}) for t in s.split(D))+'\n');x.orig=s;return x
def table(d,n):
 if n=='sym56041':return d.translate({ord(c):symval(c) for c in digits})
 raise ValueError(n)
def dictu(p):
 s=p.orig
 keys=digits+'ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ,;:<>?/()[]{}-=~!@&*^'
 order=digits+''.join(c for c,_ in Counter(s.replace(D,'')).most_common() if c not in digits)
 keys=list(keys)+['|'+c for c in keys]
 m=dict(zip(order,keys))
 assert len(m)==len(order)
 t=D.join(a.translate({ord(c):k for c,k in m.items()}) for a in s.split(D))
 vals="var text = '"+t+"';\n"
 for c in reversed(order):vals+="text = text.replace('"+m[c]+"','"+symval(c)+"');\n"
 return vals+"print(text);\n"
wrap={'sym56041':sym}
meta={'sym56041':('!@$%^&*()+=','Stack and memory machine','esolangs.org/w/index.php?title=!@$%25%5E%26*()%2B%3D&oldid=149622')}
controls={'sym56041':[('#___#____*!','12'),('#__#____;#__:!','4'),('#_%%%%%%_.','A')]}
bad={'sym56041':'#-'}
labels={k:[n,desc+' / CPython WASI'] for k,(n,desc,_) in meta.items()}
def register(reg):
 for k,(_,_,ref) in meta.items():reg(k,'python',['-B','/tools/sun56041a/guest.py',k],controls[k],ref)
def install(w):w['dictu']=dictu
