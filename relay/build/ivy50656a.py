from collections import Counter
import json,string
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def unit(n,k):
 return {'threeplus':str(n)+' !$ ','sstack56':'"'+str(n)+'/a":a:~a~','complode':str(n)+'_O','logfuck':format(n,'08b')+'.','loadstr':'load '+str(n)+' 0\nprint 1 0\n'}[k]
def dyn(s,k):return s.translate({i:unit(i,k) for i in range(256)})
class Program(str):pass
def code(s,k):
 if k=="loadstr":s=s.encode().decode("latin1")
 else:assert s.isascii()
 p=Program(('set_length 1 0\n' if k=='loadstr' else '')+D.join(dyn(t,k) for t in s.split(D))+ ('\n' if k=='threeplus' else ''))
 p.data=s
 p.lang=k
 return p
def ufsa(s):
 assert s.isascii()
 return 'i h\ni h  '+s.translate({i:'\\%03o'%i for i in range(33)}|{92:'\\\\'})+'\n'
def pack(x):
 s=x.data
 k=x.lang
 freq=Counter(s.replace(D,'')+alpha)
 letters=''.join(c for c in string.ascii_letters if c not in alpha and c not in unit(65,k))
 # Distinct prefix and free code alphabets prevent cross-boundary matches.
 n=4 if k!='loadstr' else 10
 if k=='loadstr':letters='ghjkmqsuvwxyLNRST|;:=_'
 single=letters[:-n]
 keys=list(single)+[p+v for p in letters[-n:] for v in single]
 assert len(keys)>=len(freq)
 mp=dict(zip([c for c,n in freq.most_common()],keys))
 body=D.join(t.translate(str.maketrans(mp)) for t in s.split(D))
 rules=[(c,mp[c]) for c in alpha]
 for c,v in sorted(mp.items(),key=lambda e:-len(e[1])):
  rules.append((v,unit(ord(c),k)))
 return body,rules
def dy(x):
 body,rules=pack(x)
 return 'print("set_length 1 0\\n"+"'+body+'"'+''.join('.Replace('+json.dumps(a)+','+json.dumps(b)+')' for a,b in rules)+', terminator:"")\n'
def mark(x):
 body,rules=pack(x)
 return 'state "'+body+'"\n'+''.join(a+' -> '+b+'\n' for a,b in rules)
def ag(x):
 body,rules=pack(x)
 return "s := '"+body+"';"+''.join("s := replace(s,'"+a+"','"+b+"');" for a,b in rules)+"print(s);\n"
def plain(x):
 body,rules=pack(x)
 return 'set item "'+body+'"\ntrans item ['+','.join(a+':'+b for a,b in rules)+'] item\nout item\n'
def rp(x):
 body,rules=pack(x)
 text="'"+body+"'"
 for a,b in rules:text="('"+a+"&"+b+"'/"+text+")"
 return 'print '+text+':'
wrap={k:lambda s,k=k:code(s,k) for k in ('threeplus','sstack56','complode','logfuck','loadstr')}
wrap['ufsa']=ufsa
tests={
'ufsa':[('i e\ni a  G\na e  o','Go'),('a e\na b 1 x\nb a 0 y\na e  !\n\n1010','xyxy!'),('s e\ns s 0 A\ns s 1 B\ns e  \\012\n\n010','ABA\n'),(ufsa('a b\\c'),'a b\\c')],
'threeplus':[('72 !$ 101 !$ +7 !$ !$ +3 !$','Hello'),('19 ++ +22 !','42'),('90 +-3 !$ # test\n++ !$','WX')],
'sstack56':[('"64/a"+a/b+:b:','A'),('"67/c">c/d<-d/a-:a:','B'),('"65/a""65/b"[a\\b/:a:+a/a+]:a:','AB'),('"65/g""66/g"~g~:g:','A')],
'complode':[('1 1 2 62 0 0 0 / _O','A'),('0 0 8 9 0 0 -1 / _O','H'),('0 0 0 88 1 0 0 / 1 0 0 0 0 1 / _O','X'),('65 66 _O _O','BA')],
'logfuck':[('10000010v.','A'),('1000001<1000010.^.','BA'),('100001[0;1].','C'),('(1)000100.','D')],
'loadstr':[('set_length 2 0 load 7 0 load 35 1 add 0 1 print 0 1','42'),('set_length 2 65 copy 1 0 print 1 0','A'),('set_length 2 3 load 1 1 print 0 0 subtract 1 0 compare 0 1 jump_greater 6','32'),('set_length 1 0 jump 8 print 0 0 load 7 0 print 0 0','7')]}
bad={'ufsa':'a z\na b x','threeplus':'++ x','sstack56':'"34/x"','complode':'@','logfuck':'^','loadstr':'set_length 1 0 load 4 1'}

names={'ufsa': 'UFSA', 'threeplus': '+++', 'sstack56': 'SStack', 'complode': 'Complode', 'logfuck': 'Logfuck', 'loadstr': 'Loadstring'}
refs={'ufsa': 'esolangs.org/w/index.php?title=UFSA&oldid=104632', 'threeplus': 'esolangs.org/w/index.php?title=%2B%2B%2B&oldid=148918', 'sstack56': 'esolangs.org/w/index.php?title=SStack&oldid=163676', 'complode': 'esolangs.org/w/index.php?title=Complode&oldid=76556', 'logfuck': 'esolangs.org/w/index.php?title=Logfuck&oldid=160449', 'loadstr': 'esolangs.org/w/index.php?title=Loadstring&oldid=82371'}
labels={k:[n,'Independent '+n+' subset / '+('CPython WASI' if k=='ufsa' else 'WASI SDK 35')] for k,n in names.items()}
def register(reg):
 for k in names:
  if k=='ufsa':reg(k,'python',['-B','/tools/ivy50656a/ufsa.py'],tests[k],refs[k])
  else:reg(k,'ivy50656a',[k],tests[k],refs[k])
def st(x):
 s=x.data
 counts=Counter(s.replace(D,'')+alpha)
 hosts=string.ascii_letters+'!#$&()*+,-/:;<=>[]^_{|}~'
 keys=[k for k in hosts if k not in alpha]
 ranked=list(dict.fromkeys(alpha+''.join(c for c,n in counts.most_common())))
 codes=dict(zip(ranked,keys[:-3]))
 remainder=str.maketrans(dict(zip('01.',keys[-3:])))
 rules=[(c,codes[c]) for c in alpha]+[(v,unit(ord(c),x.lang)) for c,v in codes.items()]+list(zip(keys[-3:],'01.'))
 symbols={ord(c):codes.get(c,unit(ord(c),x.lang).translate(remainder)) for c in counts}
 t='"'+D.join(z.translate(symbols) for z in s.split(D))+'"'
 for a,b in rules:t='replace "'+a+'" in '+t+' with "'+b+'"'
 return 'pout '+t
def ksm(x):
 body,rules=pack(x)
 rules.append(('E','set_length 1 0\n'))
 old=','.join(a for a,b in rules)
 new=','.join(b for a,b in rules).replace('\n','I')
 return f""".ksm
push {old}
split ,
save key
push {new}
split ,
save val
push E{body}
loop {len(rules)}
save msg
idx key _i
idx val _i
get msg
replace
endloop
save msg
push I
push 10
char
get msg
replace
emit
"""
