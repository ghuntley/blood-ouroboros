import json,string,collections
D='__INSERT_TABLE__'
A='0123456789abcdefX'
def layer(n):return '('+bin(n)[2:].translate(str.maketrans('10','[]'))+'))('
def dwt(n):return '$'+str(n)+'$o'
def luke(n):return 'PRINTC[ZERO](NUM{1,'+str(n)+'})\n'
def qwerty(n):
 digits='QWERTYUIOP'
 def num(n):
    if n<10 and n!=2:return 'Q'+digits[n]
    if n==2:return 'QWPT'
    for i in (9,8,7,6,5,4,3):
        if n%i==0:return num(n//i)+num(i)+'U'
    return num(n-1)+'QWT'
 return num(n)+'RW'
def snl(n):
 a,b=divmod(n,9)
 return (str(a) if a<10 else str(a//9)+'>9<*>'+str(a%9)+'<+')+'>9<*>'+str(b)+'<+o'
class Source(str):pass
def render(fn,s):
 return D.join(t.translate({i:fn(i) for i in map(ord,set(s))}) for t in s.split(D))
def stage(fn,tail='',head=''):
 def emit(s):
    assert s.isascii() or fn==luke
    v=Source(head+render(fn,s)+tail);v.raw=s;return v
 return emit
def graph(s):
 assert 'E' not in s.replace(D,'')
 v=Source('E'+s+'EY');v.raw=s.raw
 return v
wrap=dict(layer14=stage(layer,'\n'),dwt14=stage(dwt,'$0$\n'),lbp14=stage(luke),snl14=stage(snl,'\n'),graph14=graph,qwt14=stage(qwerty))
def dyn(d,k):
 if k=="duckdb14":return d
 if k=="dwt14":return render(dwt,render(layer,d))
 if k in ('graph14','qwt14'):return render(qwerty,d)
 return render(dict(layer14=layer,dwt14=dwt,lbp14=luke,snl14=snl)[k],d)
def pack(s,fn,extra='',pool=string.ascii_letters):
 a=s.raw
 chars=A+''.join(c for c,n in collections.Counter(a.replace(D,'')).most_common() if c not in A)
 outputs={c:fn(ord(c)) for c in chars}
 allowed=''.join(x for x in pool if x not in A+extra+''.join(outputs.values()))
 keys=list(allowed[:-4])+[x+y for x in allowed[-4:] for y in allowed[:-4]]
 mp=dict(zip(chars,keys));assert len(mp)==len(chars)
 body=D.join(''.join(x if x in A else mp[x] for x in part) for part in a.split(D))
 rules=[(x,mp[x]) for x in A]+[(mp[x],outputs[x]) for x in reversed(chars)]
 return body,rules
def duck(s):
 body,rules=pack(s,dwt)
 rules=rules[len(A):]+[(x,dyn(x,'dwt14')) for x in A]
 # Expand symbols via temporary letters to protect decimal literals.
 keys='!#%&()*+,-/:;<=>?'
 rules=[(x,y) for x,y in zip(A,keys)]+rules[:-len(A)]+[(x,dyn(y,'dwt14')) for x,y in zip(keys,A)]
 return ".mode list\n.headers off\nselect ('"+body+"')"+''.join(".replace('"+a+"','"+b+"')" for a,b in rules)+" || '$0$';\n"
def purr(s):
 body,rules=pack(s,luke)
 return 'print("'+body+'"'+''.join('.replace('+json.dumps(x)+','+json.dumps(y)+')' for x,y in rules)+')\n'
def power(s):
 raw=s.raw
 # Bound expression depth by expanding infrequent static bytes before generating the formula.
 others=[c for c,n in collections.Counter(raw.replace(D,'')).most_common() if c not in A][:12]
 keys='ghijklmnopqr'
 mapping={ord(c):keys[others.index(c)] if c in others else qwerty(ord(c)) for c in set(raw)}
 text='"E'+D.join(t.translate(mapping) for t in raw.split(D))+'EY"'
 rules=[(c,qwerty(ord(c))) for c in A]+[(k,qwerty(ord(c))) for k,c in zip(keys,others)]
 for a,b in rules:text='Substitute('+text+',"'+a+'","'+b+'")'
 return text+'\n'
def veda(s):
 body,rules=pack(s,snl)
 text=json.dumps(body)
 for a,b in rules:text='replace('+text+','+json.dumps(a)+','+json.dumps(b)+')'
 return 'show '+text+'\n'
wrap['duckdb14']=duck
wrap['lbp14']=stage(luke,'\n')
prior=dict(veda=veda,powerfx=power,purrhaps=purr)
names=dict(layer14='LayerUpon',duckdb14='DuckDB',graph14='Grapheme',qwt14='QwertyScript',dwt14='Do while true',lbp14="Luke's Box Pseudocode",snl14='Syntax Null Language')
labels={k:[v,'Independent '+v+' subset / CPython WASI'] for k,v in names.items()}
sql='.mode list\n.headers off\nselect '
controls={
 'layer14':[(layer(65),'A'),('([]]]]]])([)[])(','A'),('([[[[)([]]){})(','<')],
 'duckdb14':[(sql+'4!+3*6;','42\n'),(sql+"('XYZ').reverse();",'ZYX\n'),(sql+"('aba').replace('a','k') || '!';",'kbk!\n')],
 'dwt14':[('$72$o$105$o$0$','Hi'),('$99$$34$-o$0$','A'),('$75$<N\n!o$0$','K')],
 'graph14':[('EHIEY','HI'),('EABCEOY','3'),('FAFFBFAY','30'),('EABCEKYY','ABCABC')],
 'qwt14':[('QOQPUR','H'),('QUQIUE','42'),('QPPTE','18')],
 'lbp14':[('PRINTC[ZERO](NUM{8,9})','H'),('PRINTN[ZERO](ADD[NUM{1,1}](NUM{10,10}))','101'),('ASSIGN[NUM{1,2}](NUM{6,7})\nPRINTN[ZERO](LOCREF(NUM{1,2}))','42')],
 'snl14':[('6>7<*n','42'),('3>1<z[n-]n','3210'),('7>9<*>2<+o','A')]}
bad=dict(layer14='([',duckdb14=sql+'1+;',graph14='EABC',qwt14='Q',dwt14='$3',lbp14='PRINTC[ZERO](',snl14='z[')
ids=dict(layer14=204118,graph14=200911,qwt14=117929,dwt14=198461,lbp14=150083,snl14=166030)
refs={k:'esolangs.org/w/index.php?title='+names[k].replace(' ','_').replace("'",'%27')+'&oldid='+str(n) for k,n in ids.items()}
refs['duckdb14']='rosettacode.org/wiki/Category:DuckDB?oldid=375966'
def register(reg):
 for k in names:reg(k,'python',['-B','/tools/spr52014a/'+k+'.py'],controls[k],refs[k])
