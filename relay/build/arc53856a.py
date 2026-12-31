import string
from collections import Counter
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
names={'rasen56':'Rasen','resol56':'RESOL','cort56':'11CORTLANG','sus56':'Stupidity and Silliness','crazy56':'CRAZYLANG','wmn56':'What Mains Numbers?','abcd56':'ABCD'}
class Source(str):pass
def card(t):
 assert not len(t)%2
 return '      DATA 0,'+''.join(f'{ord(a)*256+ord(b):05d}' for a,b in zip(t[::2],t[1::2]))+'\n'
def cards(s):
 return ''.join(card(s[i:i+20]) for i in range(0,len(s),20))
def wmn(t):
 return t.replace('A'*21,'A_').replace('B'*21,'B_').replace('A'*11,'A-').replace('B'*11,'B-')
def tag(n):return chr(65+n//25)+chr(65+n%25)
def unit(n,k):
 if k=='rasen56':return ('OUT[%d,1]'%((n-20)%128)).ljust(10 if (n-20)%128<100 else 12)
 if k=='resol56':return card(unit(n,'rasen56'))
 if k=='cort56':return '0'+format(n,'b')+'\n100\n11\n'
 if k=='sus56':return f'{n}+ ! {256-n}+ '
 if k=='crazy56':return 'IM PRINTING '+tag(n)+' AS A MARIO\n'
 if k=='abcd56':
  q=abs(n-75)
  return ('A' if n>75 else 'B')*q+'D'+('B' if n>75 else 'A')*q
 if k=='wmn56':return wmn(unit(n,'abcd56'))
 raise KeyError(k)
def dyn(s,k):return s.translate({ord(c):unit(ord(c),k) for c in set(s)})
def affix(k):
 if k=='rasen56':return ''.join('SET[%d,%d] '%((n-20)%128,n) for n in range(128)).ljust(1600),'EXT\n'
 if k=='resol56':
  a,b=affix('rasen56')
  return '0     DATA 5\n'+cards(a),cards(b)+'      STOP\n'
 if k=='crazy56':return ''.join(f'I NEED {n} {tag(n)}\n' for n in range(128)),'FINE ILL LEAVE\n'
 if k=='sus56':return '.\n0 1 ','\n'
 if k=='abcd56':return 'A'*75,'\n'
 if k=='wmn56':return wmn('A'*75),'\n!\n'
 return '',''
def code(s,k):
 if k in ('resol56','wmn56'):s=s.data
 else:s=s.encode().decode('latin1')
 a,b=affix(k)
 assert ord(max(s))<128 or k not in ('crazy56','rasen56')
 x=Source(a+D.join(dyn(t,k) for t in s.split(D))+b)
 x.pre=a;x.post=b;x.lang=k;x.data=s
 return x
wrap={k:lambda s,k=k:code(s,k) for k in names}
def packed(x):
 freq=Counter(x.data.replace(D,'')+alpha)
 k=x.lang
 banned='ABCDFGHJKMOPQUVWYZz' if k=='cort56' else 'QZz'
 alphabet=''.join(c for c in string.ascii_letters if c not in banned+alpha+unit(65,k) and (k!='crazy56' or c.islower()))
 n=9 if len(alphabet)<25 else 5
 single=alphabet[:-n]
 keys=list(single)+[a+b for a in alphabet[-n:] for b in single]+[a+b+c for a in alphabet[-n:] for b in alphabet[-n:] for c in single]
 mp=dict(zip((c for c,_ in freq.most_common()),keys))
 body=D.join(t.translate(str.maketrans(mp)) for t in x.data.split(D))
 rules=[(c,mp[c]) for c in alpha]+[(z,unit(ord(c),k)) for c,z in sorted(mp.items(),key=lambda e:-len(e[1]))]
 return body,rules
pats={'puma':"show('MYPAYLOAD');\n",'lipi':"print('MYPAYLOAD');\n",'tova':'print("MYPAYLOAD")\n','bns':'dekhi "MYPAYLOAD"\n','cascade':'console.log("MYPAYLOAD")\n','mkcode':'fn main() { print("MYPAYLOAD") }\n','cobalt':"out 'MYPAYLOAD'\n",'lahlang':'eh listen lah oi "MYPAYLOAD"; ok lah bye\n','rip':'say "MYPAYLOAD"\n'}
cases={'bns':'wmn56 abcd56','mkcode':'sus56','cobalt':'cort56','cascade':'resol56 rasen56','puma':'crazy56'}
def emit(x,pat):
 q=pat[pat.index('MYPAYLOAD')-1]
 body,rules=packed(x)
 def lit(t):return q+t.replace('\n','\\n')+q
 expr=(lit(x.pre)+'+' if x.pre else '')+lit(body)+''.join('.replaceAll('+lit(a)+','+lit(b)+')' for a,b in rules)
 if x.post:expr+='+'+lit(x.post[:-1])
 else:expr=expr+'.slice(0,-1)'
 s=pat.replace(q+'MYPAYLOAD'+q,expr)
 return s
hosts={k:lambda s,k=k:emit(s,pats[k]) for k in cases}
tests={
 'rasen56':[('SET[0,65] OUT[0,1] EXT','A'),('SET[0,22] SET[1,20] ADD[0,1,2] OUT[2,0] EXT','42'),('JMP[30] ADC[68] SBC OTC[1] EXT','C'),('SET[0x1,70] MOV[1,2] OUT[1,0] OUT[2,1] EXT','0F')],
 'resol56':[('0     DATA 4\n      DATA 0,23125425157546133742526705450266\n      STOP\n','HELLO WORLD!\n'),('0     DATA 5\n      IF 1,2\n      DATA 0,00000\n      DATA 0,16706\n      STOP\n','AB'),('0     DATA 5\n      IF 3,3\n      DATA 0,8224282285\n      STOP\n','ABAm')],
 'cort56':[('01000000\n01\n101\n100','A'),('011\n010110\n111\n100','B'),('011\n01000110\n110\n100','C'),('010\n010000001\n1000\n100','A')],
 'sus56':[('.\n0 1 52+ !','4'),('.\n0 1 22+ 43+ ! 1+ !','AB'),('.\n0 1 320+ 0( 7+ ) ! 0/ 3+ !','@C')],
 'crazy56':[('I NEED 65 H\nIM PRINTING H AS A MARIO','A'),('I NEED 6 SIX\nMODIFY THE NERONS IN YOUR BRAIN TO SET SIX TO SIX ADDITIONBUTSOMETIMESBIGGERANSWER 7\nIM PRINTING SIX AS A NUMBER','42'),('I NEED 67 V\nPOSSIBLY SCARY V\nIM PRINTING V AS A NUMBER\nIM PRINTING V AS A MARIO','C')],
 'wmn56':[('Q-!','Q'*11),('>XOK!skip','OK'),('A_<!','A'*21+'2'),('<<!','01')],
 'abcd56':[('A'*65+'D','A'),('A'*67+'BDBD','BA'),('A'*68+'DAADD','DFF')]}
bad={'rasen56':'MOV[0,65536]','resol56':'0     DATA 5\n      DATA 0,12\n      STOP\n','cort56':'100','sus56':'.\n0 0 55+ !','crazy56':'IM PRINTING UNKNOWN AS A MARIO','wmn56':'-!','abcd56':'A?'}
refs= {'rasen56': 'esolangs.org/w/index.php?title=Rasen&oldid=127296', 'resol56': 'esolangs.org/w/index.php?title=RESOL&oldid=75020', 'cort56': 'esolangs.org/w/index.php?title=11CORTLANG&oldid=101354', 'sus56': 'esolangs.org/w/index.php?title=Stupidity_and_Silliness&oldid=200834', 'crazy56': 'esolangs.org/w/index.php?title=CRAZYLANG&oldid=197061', 'wmn56': 'esolangs.org/w/index.php?title=What_Mains_Numbers%3F&oldid=84425', 'abcd56': 'esolangs.org/w/index.php?title=ABCD&oldid=78875'}
labels={k:[n,'Independent '+n+' subset / WASI SDK 35'] for k,n in names.items()}
def register(reg):
 for k in names:reg(k,'arc53856a',[k],tests[k],refs[k])
