import json,functools
D='__INSERT_TABLE__'
class Program(str):pass
forms={'sw58':lambda n:str(n)+' OUT > ','wheel58':lambda n:''.join('eb' if k=='1' else 'wb' for k in format(n,'08b'))+'v','van58':lambda n:'set a '+str(n)+'\noat a\n','grav58':lambda n:f'{n//64}8*{n//8%8}+8*{n%8}+.'}
def encode(s,k):return s.translate({i:forms[k](i) for i in range(128)})
def numeric(k,x,y,s):
 assert s.isascii()
 p=Program(x+D.join(encode(a,k) for a in s.split(D))+y);p.raw=s
 return p
def eagle(p):
 s=p.raw
 t=json.dumps(s)[1:-1].replace('\\"',r'\x22').replace("'",r'\x27').replace('#',r'\x23').replace('$',r'\x24')
 return "konstante data='"+t+"';shfaq(data.replace(/[^]/g,function(c){return c.charCodeAt(0)+' OUT > '}));\n"
def dcg(p):
 s=p.raw
 body='main --> "xx", codes('+json.dumps(s)+'), "\\n".\ncodes([]) --> [].\ncodes([X|Xs]) --> row(X), codes(Xs).\n'
 return body+''.join(f'row({i}) --> "{forms["wheel58"](i)}".\n' for i in sorted(set(map(ord,s+'0123456789abcdefX'))))
def version(p):
 s=p.raw
 parts=s.replace('"','\n"\n').split('\n')
 # Version strings are literal and delimited by a double quote.
 import re
 parts=re.findall(r'[^"\n]+|["\n]',s)
 init='A: T = ""\n'+''.join('A: CAT = '+('EOL' if t=='\n' else 'CHR "34"' if t=='"' else '"'+t+'"')+'\n' for t in parts)
 return init+'''0: OUTPUT = "set a "
0: OUTPUT = ORD T
0: OUTPUT = EOL
0: OUTPUT = "oat a"
0: OUTPUT = EOL
0: T = POP T
0: S = "A|"
0: CAT = LEN T
0: IGNORE = S
'''
def alight(p):
 s=p.raw
 assert s.endswith('\n') and '\n' not in s[:-1]
 words='"'+s[:-1].replace('"','" [34] + "')+'"'
 # Build list expression in postfix form.
 words=' '.join('"'+part+'"' + (' [34] + ' if i==0 else ' + [34] + ') for i,part in enumerate(s[:-1].split('"')[:-1]))+' "'+s[:-1].split('"')[-1]+'"'+(' +' if '"' in s else '')+' [10] +'
 prefix='begin;var t;set t text{};var i;set i 0.5;var r;var b;set b 39;out b;set b 10;out b;set b 64;out b;'
 body='set r emit{at{t,i}};set i i 1 +;skip i len{t} >;turn right;'
 left=len(prefix)-1;right=left+len(body)
 lines=[prefix+body+'set b 126;out b;end;']
 for a,b in zip('thgir nrut','turn right'):lines.append(' '*left+a+' '*(right-left-1)+b)
 lines.append(' '*left+';thgir nrut'+';'*(right-left-10))
 emit=['func emit{n}','var x']
 for e in ['trunc{n 64 /} 48 +','56','42','trunc{n 8 /} trunc{n 64 /} 8 * - 48 +','43','56','42','n trunc{n 8 /} 8 * - 48 +','43','46']:emit+=['set x '+e,'out x']
 return '\n'.join(lines+[';'.join(emit+['end 0;']),'func text{};end '+words+';'])+'\n'
wrap=dict(sw58=functools.partial(numeric,'sw58','','\n'),dcg58=dcg,wheel58=functools.partial(numeric,'wheel58','xx','\n'),vers58=version,van58=functools.partial(numeric,'van58','',''),alight58=alight,grav58=functools.partial(numeric,'grav58',"'\n@",'~'))
hosts={'eaglescript':eagle}
refs={
'sw58':('Stack whack','Tape translation, arithmetic and loops','esolangs.org/w/index.php?title=Stack_whack&oldid=191540'),
'dcg58':('DCG','Definite clause grammar generation with list recursion','github.com/Anniepoo/swipldcgtut/blob/c03cbd0e3dffc8baedf03b32a3c020a41c9fd572/dcgcourse.adoc'),
'wheel58':('𝕆','Bit wheel with conditional operations, repetition and tape output','esolangs.org/w/index.php?title=%F0%9D%95%86&oldid=203677'),
'vers58':('Version2','Ignorance spaces, prefix expressions and ordinal conversion','esolangs.org/w/index.php?title=Version2&oldid=71020'),
'van58':('Vanhauser','Register operations, loops and conditions','esolangs.org/w/index.php?title=Vanhauser&oldid=207590'),
'alight58':('Alight','Directional command grid, functions and half-indexed character lists','esolangs.org/w/index.php?title=Alight&oldid=205840'),
'grav58':('Gravbox','Single-ball gravity and stack machine','esolangs.org/w/index.php?title=Gravbox&oldid=140468')}
labels={n:[t,x+' / CPython WASI'] for n,(t,x,r) in refs.items()}
controls={
'sw58':[('64 1 ADD OUT','A'),('69 3 SUB OUT','B'),('67 OUT > 68 OUT','CD'),('-191 OUT','A')],
'dcg58':[('main --> a, b, a.\na --> "one".\nb --> "two".','onetwoone'),('main --> item(66), item(65).\nitem(65) --> "a".\nitem(66) --> "b".','ba'),('main --> tokens("011").\ntokens([]) --> [].\ntokens([C|Cs]) --> val(C), tokens(Cs).\nval(48) --> "F".\nval(49) --> "T".','FTT')],
'wheel58':[('ebebv','11000000'),('x4(eb)v','240'),('dg(e)nv','00000001'),('xxb6(qb)ev','\x7f')],
'vers58':[('a: OUTPUT = CHR "65"\na: IGNORE = "*"','A'),('a: X = "xyz"\na: OUTPUT = ORD POP X\na: IGNORE = "*"','121'),('a: IGNORE = "bad*"\nbad1: OUTPUT = "no"\nb: OUTPUT = SUCC "6"\nb: IGNORE = "*"','7')],
'van58':[('set a 60\nset a a + 5\noat a','A'),('set a 3\nwhl (a != 0) {\noit a\ndec a\n}','3 2 1 '),('set c 322\ncif (c > 0) {\noat c\n}','B')],
'alight58':[('begin;var a;set a 6 11 *;out a;end;','B'),('begin;var t;set t "abc";var c;set c at{t,1.5};out c;end;','b'),('begin;var c;set c double{35};skip left;out c;out c;end;\nfunc double{n};end n 2 *;','F')],
'grav58':[("'\n@88*1+.~",'A'),("'\n@H^..~",'HH'),("'\n@99*1-.~",'P'),("'\nG\n.\n~",'G')]}
negative=dict(sw58='64 BAD',dcg58='main --> absent.',wheel58='3(e',vers58='X: OUTPUT = ORD ""',van58='set z 3',alight58='begin;var x;set x at{t,1};end;',grav58="'\n@+~")
def register(reg):
 for n,(_,_,ref) in refs.items():reg(n,'python',['-B','/tools/spr52058a/'+n+'.py'],controls[n],ref)
