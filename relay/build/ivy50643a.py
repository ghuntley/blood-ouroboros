import json,re
D='__INSERT_TABLE__'
codes=tuple('SQ '+str(i)+'\n' for i in range(128))
def numeric(s):return ''.join(map(codes.__getitem__,s.encode('ascii')))
class Encoded(str):pass
def tono(s):
 t=Encoded(D.join(map(numeric,s.split(D))))
 t.target=s
 return t
def aden(t):
 if isinstance(t,Encoded):
  return 'main\n    = s '+json.dumps(t.target)+'\n    = i 0\n    while (lt i (s.length))\n        print "SQ" (s.codePointAt i)\n        = i (+ i 1)\n'
 return 'main\n    print '+json.dumps(t.rstrip('\n'))+'\n'
def cg(s):return "say('"+s.replace('\\','\\\\').replace("'","''").replace('\n','\\n')+"')\n"
def ty(s):return 'print['+json.dumps(s)+']\n'
def zp(s):return ' '.join(str(ord(c)) if c in '"|\n' and len(c)==1 else '"'+c+'"' for c in re.split(r'(["|\n])',s) if c)+'SrOsDrFe\n'
def ar(s):
 assert s.endswith('\n') and '|' not in s
 return json.dumps(s[:-1])+'\n'
wrap={'tono43':tono,'aden43':aden,'cong43':cg,'tyco43':ty,'zplex43':zp,'aren43':ar}
labels={
 'tono43':['Tonoco','Tonoco box network and stream execution / CPython WASI'],
 'aden43':['Adenine','Haystack scalar calls and while loops / CPython WASI'],
 'cong43':['conGolog','ConGolog ground action interpreter / CPython WASI'],
 'tyco43':['Tyco','TyCO single-use channels and print / CPython WASI'],
 'zplex43':['Zetaplex','Zetaplex linear stack and output / CPython WASI'],
 'aren43':['Arendelle','Arendelle scalar spaces, branches and titles / CPython WASI']}
refs={'tono43':'esolangs.org/w/index.php?title=Tonoco&oldid=94837','aden43':'github.com/jimwhite/adenine/tree/4c37341bfa5f9741d18933f3d260986fb04e7d54/core/src/java/edu/mit/lcs/haystack/adenine','cong43':'www.diag.uniroma1.it/~degiacomo/papers/2000/DeLL00aiCongologFound.pdf#page=35','tyco43':'www.di.fc.ul.pt/~vv/papers/lopes.figueira.etal_conc-prog-env.pdf#page=3','zplex43':'esolangs.org/w/index.php?title=Zetaplex&oldid=24778','aren43':'rosettacode.org/wiki/Category:Arendelle?oldid=255583'}
tests={
 'tono43':[('CAMCMHSA2SA4SM7','42'),('CAQSA64SA1DAQSA1SA1','A'),('CTQCGQST1ST90SG1','Z'),('CUHCOHSU23SO0','23')],
 'aden43':[('main\n    = n 6\n    print (* n 7)','42\n'),('main\n    = i 2\n    while (lt i 5)\n        print i\n        = i (+ i 1)','2\n3\n4\n'),(aden(tono('az')),'SQ 97\nSQ 122\n'),('main\n    print (append "a" "b")','ab\n')],
 'cong43':[("seq(say('Hi'),say('!'))",'Hi!'),("conc(seq(say('x'),say('z')),say('y'))",'xyz'),("if(false,nil,say('ok'))",'ok')],
 'tyco43':[('new z z![9] | z?(w)=print[w]','9'),('new x x?(a)=print[a] | x!["hi"]','hi'),('new a new b b![3] | a![5] | a?(k)=print[k] | b?(v)=print[v]','53')],
 'zplex43':[('"abc"OsDrFe','cba'),('65 66 67SrOsDrFe','ABC'),('78 79Dr"yes"SrOsDrFe','yes')],
 'aren43':[('(n,7)"| @n * 6 |"','42\n'),('(x,5){@x % 2 = 0,"even","odd"}','odd\n'),('(x,3)(y,@x+2)"answer | @y |"','answer 5\n')]}
bad={'tono43':'CA!','aden43':'main\n    print (missing 3)','cong43':'if(true,nil)','tyco43':'z![3]','zplex43':'"abc"SrXXFe','aren43':'"| @unset |"'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/ivy50643a/go.py',k],tests[k],refs[k])
