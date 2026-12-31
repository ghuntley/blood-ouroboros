from json import dumps
D='__INSERT_TABLE__'
class Body(str):pass
def enc(n):
    if n<10:return str(n)
    return min((enc0[n//a]+str(a)+'*'+(str(n%a)+'+' if n%a else '') for a in range(2,10)),key=len)
enc0=[]
for i in range(128):enc0.append(enc(i))
def speed(s):return s.translate({i:enc0[i]+'o' for i in range(128)})
def slink(s):return s.translate({i:'$%s.'%i for i in range(128)})
def speedcode(s):
    assert s.isascii()
    x=Body(D.join(speed(p) for p in s.split(D)))
    x.payload=s
    return x
def obj3(s):
    p="obj M is pr QID . op msg : -> Id . eq msg = '"
    q=" . endo red msg ."
    x=Body(p+s+q)
    x.body=(p,s.payload,q)
    return x
def vorpal(s):
    p,s,q=s.body
    a=''.join(sorted(set(s.replace(D,'')+'0123456789abcdefX')))
    return 's = '+dumps(s)+'\na = '+dumps(a)+'\nt = new()\n'+''.join('t[%d] = "%s"\n'%(i,speed(c)) for i,c in enumerate(a))+dumps(p)+'.put()\nfor(i = 0, i < s.length(), i = i + 1){\n t[a.find(s.substring(i,1))].put()\n}\n'+dumps(q)+'.put()\n'
def slinkcode(s):
    assert s.isascii()
    x=Body(D.join(slink(p) for p in s.split(D)))
    x.payload=s
    return x
def mathcad(s):
    return 's := '+dumps(s.payload)+'\nf(s) :=\n r <- ""\n for c in str2vec(s)\n r <- concat(r,"$",num2str(c),".")\n r\nf(s) =\n'
def larp(s):return 'START\nWRITE '+dumps(s.removesuffix('\n'))+'\nEND'
def florid(s):return '?- sys.echo@('+dumps(s).replace("'",r"\u0027").replace("$",r"\u0024").replace(chr(96),r"\u0060")+').\n'
wrap=dict(florid52040=florid,larp52040=larp,mathcad52040=mathcad,slink52040=slinkcode,vorpal52040=vorpal,obj352040=obj3,speed52040=speedcode)
names=['Florid','LARP','Mathcad','Slink','Vorpal','OBJ3','Speedrun']
links=['dbis.informatik.uni-freiburg.de/content/projects/Florid/florid_manual.pdf','pldb.io/concepts/larp.html','support.ptc.com/help/mathcad/r11.0/en/PTC_Mathcad_Help/string_functions.html','esolangs.org/w/index.php?title=Slink&oldid=145381','rosettacode.org/mw/index.php?title=Sieve_of_Eratosthenes&oldid=423217#Vorpal','cseweb.ucsd.edu/~goguen/courses/230/obj/builtins.html','esolangs.org/w/index.php?title=Speedrun&oldid=175887']
labels={k:[n,'Independent '+n+' subset / Python WASI'] for k,n in zip(wrap,names)}
tests={
'florid52040':[('?- sys.echo@("Hi").','Hi'),('edge(a,b). edge(b,c). path(X,Z) :- edge(X,Y),edge(Y,Z). ?- sys.eval. ?- path(a,Z).','c\n'),('p(a,b). p(c,b). ?- p(X,b).','a\nc\n')],
'larp52040':[('START\nN = 6\nWRITE N * 7\nEND','42\n'),('START\nIF 5 < 2 THEN\nWRITE 0\nELSE\nWRITE 1\nENDIF\nEND','1\n'),('START\nWRITE "hi"\nEND','hi\n')],
'mathcad52040':[('a := 6\na * 7 =','42'),('concat("abc","xy") =','abcxy'),('strlen(substr("abcde",1,2)) =','2'),('f(s) :=\n r <- ""\n for n in str2vec(s)\n r <- concat(r,num2str(n))\n r\nf("AB") =','6566')],
'slink52040':[('$6&&$36+%','42'),('$65.$66.','AB'),('$7^>$4%<$9%','49')],
'vorpal52040':[("('go' + 2).print()","go2\n"),('for(i = 1, i <= 3, i = i + 1){\ni.put()\n}','123'),("'abcd'.substring(1,2).print()","bc\n")],
'obj352040':[("obj M is pr QID . op a : -> Id . eq a = 'yes . endo red a .",'yes'),("obj M is pr QID . op swap : Id -> Id . eq swap('a) = 'b . endo red swap('a) .",'b'),("obj M is pr QID . op a : -> Id . op b : -> Id . eq a = b . eq b = 'ok . endo red a .",'ok')],
'speed52040':[('89*o','H'),('88*1+o','A'),('99*2-o','O')]}
bad=dict(zip(wrap,['?- sys.echo@(x).','START\nWRITE UNKNOWN\nEND','unknown(1) =','<','unknown.put()','obj M is pr QID . endo red missing .','+o']))
def register(reg):
    for k,link in zip(wrap,links):reg(k,'python',['-B','/tools/spr52040a/main.py',k],tests[k],link)
