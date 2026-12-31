import json,re
import spire48662a as old
D='__INSERT_TABLE__'
ABC=old.ABC
def ords(s):return ''.join(str(ord(c))+'B^O' for c in s)
def tham(s):return D.join(map(ords,s.split(D)))+'='
def mapping(d):return d.translate(str.maketrans(ABC,'abcdefghijklmnopq'))
def dyn(d,k):
 if k=='tham':return d.translate({ord(c):ords(old.whenc(c)) for c in ABC})
 return mapping(d)
def overload61(s):
 def emit(t):return ''.join("'"+x+'!' for x in t)
 letters='rstuvwxyz0123456789ABCDEF+():;'
 import collections;tokens=[k for k,v in collections.Counter(re.findall(r'\d+B\^O',s)).most_common()]
 keys=dict(zip(tokens,letters))
 init=''.join("'"+mapping(c)+'['+emit(dyn(c,'tham'))+']' for c in ABC)
 init+=''.join("'"+v+'['+emit(k)+']' for k,v in keys.items())
 def code(t):return ''.join(keys.get(n,emit(n)) for n in re.findall(r'\d+B\^O|.',t))
 return init+D.join(code(t) for t in s.split(D))
def dot(s):
 assert not set('$#-\n ') & set(s)
 return '.-$'+s+'$'
def cosmic(s):
 assert not set(',{}\n#') & set(s)
 return "DEFINE symbols '. {"+s+"}\nINTEGERS ONE '. 1\nsymbols result '. INDEX(ONE)\nPRINT '. result"
def file(s):
 assert '"' not in s
 return '/programminginterept.int inputs "/print/print.scr inputs "'+s+'""'
def sda(s):
 assert '\r' not in s
 return '( end\nstop\n)\n( print\npop\nintroduce\nrun loop\n)\n( loop\nlength\nnotempty print end\n)\n'+'welcome 10\n'.join('welcome 36\n'.join('asciify '+u+'\n' for u in reversed(t.split('$'))) for t in reversed(s.split('\n')))+'run loop\n'
def cv(s):
 l,r=s.removesuffix('\n').split(D)
 return 'import Sys\nfunc main():\n    m := Dict'+json.dumps({c:mapping(c) for c in ABC})+'\n    out := '+json.dumps(l)+'\n    for c := "'+D+'".iter():\n        out += m[c]\n    Sys::println(out + '+json.dumps(r)+')\n'
wrap={'sdapl':sda,'filecode61':file,'cosmic61':cosmic,'dots61':dot,'overload61':overload61,'tham':tham}
labels={
 'sdapl':['SDAPL','Stack functions, jumps, ASCII, arithmetic subset / CPython WASI'],
 'filecode61':['FileCode','Print, join and variable commands in memory / CPython WASI'],
 'cosmic61':['Cosmic','Finite sets, index and binary operations subset / CPython WASI'],
 'dots61':["Dot's",'Single track with variable, spaces, skips and output / CPython WASI'],
 'overload61':['Overload','Stack manipulation and named function subset / CPython WASI'],
 'tham':['ThaM','Arithmetic, stack transfers and numeric/byte output subset / CPython WASI']}
def fc(t):return '/programminginterept.int inputs "'+t+'"'
tests={
 'sdapl':[('welcome 6\nwelcome 7\nmul\nintroduce #','42'),('asciify abc\nintroduce\nintroduce','ab'),('welcome 5\nclone\nadd\nintroduce #','10')],
 'filecode61':[(fc('/var/new/varcreate.vc inputs "v" & /var/increment/increment.scr inputs "v" "7" & /print/print.scr inputs v'),'7'),(file("hello"),"hello"),(fc('/print/print.scr inputs /join.re inputs "foo" "bar"'),'foobar')],
 'cosmic61':[("OPERATION MUL '. X*Y\nPRINT '. MUL(6,7)",'42'),("DEFINE A '. {one,two,three}\nA X '. three\nDEFINE B '. {yes,no}\nB Y '. INDEX(X)\nPRINT '. Y",'yes'),("OPERATION SUB '. X-Y\nPRINT '. SUB(9,7)",'2')],
 'dots61':[('.-#I#-$#-am$','I am'),('.-#A#-#nil#-$x#$','x'),('.-2xy$z$','z')],
 'overload61':[("'a:!!","aa"),("'f['x!]ff","xx"),("'A'B-!!","AB")],
 'tham':[('6,7*B^N=','42'),('65B^a^O=','A'),('5B^B+B^N=','10')]}
negative=dict(zip(labels,['pop','/print/print.scr inputs "a"',"PRINT '. unknown",'.-$open','!','B^N=']))
def register(reg):
 from urllib.parse import quote
 for (k,(n,_)),v in zip(labels.items(),[175441,71293,177056,132479,199277,71009]):
  reg(k,'python',['-B','/tools/arc49761a.py',k],tests[k],'https://esolangs.org/w/index.php?title='+quote(n)+'&oldid='+str(v))
