import json,string
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
def heli(i):
    # Express a byte as q * 9 + r on the Starstuff stack.
    def const(n):
        if n<10:return [n]
        return const(n//9)+[9,14]+([n%9,12] if n%9 else [])
    return ''.join(chr(n+(81 if n<4 else 54)) for n in const(i)+[21])
def enc(i,k):
    if k=='heli13':return heli(i)
    if k=='pointer13':return 'out &'+str(i)+'.;'
    if k in ('taiwan13','charms13'):return str(i)+'.'
    raise KeyError(k)
def table(d,k):return d.translate({ord(c):enc(ord(c),k) for c in set(d)})
def make(s,k):
    a,b=[table(t.encode().decode("latin1") if k in ("charms13",) else t,k) for t in s.split(D)]
    pre,end={'heli13':('',''),'pointer13':('','\n'),'charms13':('charms ','﹔print﹔give up﹔')}[k]
    if k=='charms13':
        assert b.endswith('.');b=b[:-1]
    v=Program(pre+a+D+b+end)
    v.raw=s
    return v
def taiwan(s):
    p=Program('輸出 "'+s+'"\n')
    p.raw=s.raw
    return p
def tofunction(p):
    s=p.raw
    assert s.isascii()
    letters=set(s.replace(D,'')+A)
    excluded=set("".join(heli(i) for i in range(128))+A+"'\\;/")
    pool=[c for c in string.ascii_letters+string.digits+'!#$%&()*+,-.:=?@[]^_{|}' if c not in excluded]
    from collections import Counter
    mapping=dict(zip(Counter(s.replace(D,'')+A).keys(),pool[1:]+[pool[0]+x for x in pool[1:]]))
    assert set(mapping)==letters
    rules=[(mapping[c],heli(ord(c))) for c in sorted(letters,key=lambda c:-len(mapping[c]))]+[(c,heli(ord(c))) for c in A]
    text=D.join(x.translate(str.maketrans(mapping)) for x in s.split(D))
    return ''.join("define '"+a+"' => '"+b+"'; " for a,b in rules)+"input '"+text+"';\n"
def ekush(p):
    return 'rakho s = '+json.dumps(p.raw)+'\nbolo("${s.split(\'\').map(c=>\'out &\'+c.charCodeAt(0)+\'.;\').join(\'\')}")\n'
def l0(p):
 from collections import Counter
 assert p.raw.endswith('\n')
 raw=p.raw[:-1].encode().decode('latin1')
 freq=Counter(raw.replace(D,'')+A)
 letters='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 keys=list(letters[:-7])+[p+v for p in letters[-7:] for v in letters[:-7]]
 mp=dict(zip([c for c,n in freq.most_common()],keys))
 body=D.join(t.translate(str.maketrans(mp)) for t in raw.split(D))
 rules=[(c,mp[c]) for c in A]
 for c,v in sorted(mp.items(),key=lambda e:-len(e[1])):
  rules.append((v,enc(ord(c),'charms13')))
 return "print('\\u8f38\\u51fa \\x22charms '+'"+body+"'"+''.join(".replace('"+a+"','"+b+"')" for a,b in rules)+"+'10\\ufe54print\\ufe54give up\\ufe54\\x22')\n"
wrap={k:(lambda s,k=k:make(s,k)) for k in ('heli13','pointer13','charms13')}
wrap.update(taiwan13=taiwan,tofunction=tofunction,ekush=ekush,l0puh=l0)
spots=[(4,'tofunction heli13 gswz'),(18,'ekush pointer13 lumelang'),(1,'l0puh taiwan13 charms13 zenc')]
source={
'heli13':('Helios',89221,'Starstuff modulo compiler and signed integer stack'),
'pointer13':('Pointer Calculus',189768,'pointer expressions and heap variables'),
'taiwan13':('中文（繁體，台灣）',181517,'Traditional Chinese integer and text statements'),
'charms13':('A Language Programmed While Listening to Godspeed You! Black Emperor',141312,'bite arithmetic and charms arrays'),}
labels={n:[name,'Independent '+desc+' / CPython WASI'] for n,(name,rev,desc) in source.items()}
tests={
'heli13':[('?>DOK7BK','HI'),('<=DL','42'),('99BL','6')],
'pointer13':[('out &65.;','A'),('let x = &68.; out *2x;','B'),('let x; x = &67.; out x;','C')],
'taiwan13':[('輸出 20加22','42'),('定義 甲 為 整數 賦值為 9\n讓 甲 減去 3\n輸出 甲','6'),('輸出 "Hi[換行]"','Hi\n')],
'charms13':[('charms 65. 66﹔print﹔give up﹔','AB'),("bite '0'﹔bite '9'﹔difference﹔print﹔give up﹔",'9'),("bite '!'﹔dup﹔sum﹔print﹔give up﹔",'66')],}
negative={'heli13': ('K', 'empty stack'), 'pointer13': ('out *.;', 'null dereference'), 'taiwan13': ('未知', 'unknown statement'), 'charms13': ('print﹔', 'give up required')}
def register(reg):
 from urllib.parse import quote
 for n,(name,rev,desc) in source.items():
    ref='esolangs.org/w/index.php?title='+quote(name.replace(' ','_'))+'&oldid='+str(rev)
    reg(n,'python',['-B','/tools/spr52013a/'+n+'.py'],tests[n],ref)
