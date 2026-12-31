import json,string,re
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
def literal(c):return '#'+str(ord(c))+'#O'
def enc(d):return d.translate({ord(c):literal(c) for c in set(d)})
def yat(s):return 'S'+D.join(enc(x) for x in s.split(D))+'E'
def table(d,k):
 if k=='yat39':return enc(d)
 t=d.replace('a','A').replace('e','E')
 if k=='w39':return t
 t=t.translate({ord(c):"'"+c for c in set(t)})
 return t[::-1] if k=='noerr39' else t
def cind(s):return 'execute(){host.print('+json.dumps(s)+');}'
def gen(s):
 assert '\n' not in s
 return 'Msg('+' + \'"\' + '.join('"'+x+'"' for x in s.split('"'))+')'
def code(c):
 n=ord(c)
 return '*'.join('+' if a=='1' else '' for a in bin(n)[2:])+'a'+'-'*n
def w(s,yat_mode=False):
 assert s.isascii()
 parts=s.split(D)
 if yat_mode:
  parts=[re.findall(r'#[0-9]+#O|.',x) for x in parts]
 mapping=dict(zip(map(literal,abc) if yat_mode else abc,table(abc,'w39')))
 avail=[c for c in string.ascii_letters+string.punctuation if c not in 'lae+-*/^o();"\'\\|' and c not in mapping.values()]
 from collections import Counter
 for c,n in Counter(c for part in parts for c in part).most_common():
  if c not in mapping and avail:mapping[c]=avail.pop(0)
 def emit(token):return ''.join(code(ch) for ch in token)
 pre=' '.join(k+' (;'+emit(c)+';)' for c,k in mapping.items())+' '
 return pre+D.join(''.join(mapping.get(c) or emit(c) for c in p) for p in parts)+'e'
def frack(s):
 return D.join(''.join("'"+c for c in p) for p in s.split(D))
def noerr(s):
 assert 'l' not in s and '"' not in s and all(32<=ord(x)<127 for x in s)
 return '0"'+s[::-1].replace(D[::-1],D)+'"r|\n'
def source(s):
 assert s.endswith('\n')
 if D not in s:return 'raw_display('+json.dumps(s[:-1])+');\n'
 a,b=s[:-1].split(D)
 return ('const s = "'+D+'"; let r = ""; let i = 0; while (!is_undefined(char_at(s, i))) { const t = char_at(s, i); r = (t === "a" ? "A" : t === "e" ? "E" : t) + "\'" + r; i = i + 1; } raw_display('+json.dumps(a)+' + r + '+json.dumps(b)+');\n')
wrap=dict(gx39=gen,cind39=cind,source39=source,noerr39=noerr,frack39=frack,w39=lambda s:w(s,True),yat39=yat)
labels={
'yat39':['YATDEL','Single horizontal pointer and stack arithmetic'],
'gx39':['GeneXus','Procedure character messages and composition'],
'cind39':['Cind','execute, typed locals and host streams'],
'source39':['Source','Source 3 constants, scalars and character folds'],
'noerr39':['NoError','Stack, string mode and mini modules'],
'frack39':['Frackit','Exact fraction stack and conditional branches'],
'w39':['Ẅ','Command definitions and accumulator']}
for t in labels.values():t[1]+=' subset / CPython WASI'
cases={
'yat39':[('S#6##7#*oE','42'),('S#3##10#-oQ','7'),('S(abc)OOOE','abc'),(yat('Hello!'),'Hello!')],
'gx39':[('&x = "A" + NewLine() + "B"\nMsg(&x, status)','A\nB'),("Msg(Concat('Alpha','Beta'), nowait)\nMsg('first')",'firstAlphaBeta'),(gen('He said "yes"'),'He said "yes"')],
'cind39':[('execute(){int x=45; host.println(x-3);}','42\n'),('execute(){int i=4; host.print(--i);host.println(i+5);}','38\n'),(cind('Hello!\n'),'Hello!\n')],
'source39':[('const n = 6; display(n * 7);','42\n'),('raw_display(char_at("tree", 2));','e\n'),(source('test\n'),'test\n'),('const s="abc";let r="";let i=0;while(!is_undefined(char_at(s,i))){const t=char_at(s,i);r=(t === "b" ? "!" : t) + r;i=i+1;}raw_display(r);','c!a\n')],
'noerr39':[('67*.|','42'),('4s.3c.|','1627'),('0"KO"r|','OK')],
'frack39':[('#2#3/*.', '2/3'),("#1('T|'F)#2('T|'F)",'TF'),(frack('abc'),'abc'),('#7:#2**.','98')],
'w39':[('i (;+;) d (;-;) s (;^;) iiisdoe','8'),('+++*^oe','36'),(w('Hi'),'Hi')]}
bad=dict(yat39="S#x#OQ",gx39='Msg(&missing)',cind39='execute(){host.print(missing);}',source39='const a=1;const a=2;',noerr39='\x01',frack39='#0',w39='x (;+;) ye')
def register(reg):
 refs={"yat39":"github.com/HecknTarnation/YATDEL/blob/a989bcefb2da20382d2a2c3e2340289c7f165da7/src/yatdel/Pointer.java",'gx39':'docs.genexus.com/en/wiki?31635,Msg+command','cind39':'rosettacode.org/wiki/99_bottles_of_beer?oldid=423485#Cind','source39':'github.com/source-academy/js-slang/tree/d2b094839da505cc6a8fee22d69804ae5bd75b5a/src','noerr39':'esolangs.org/w/index.php?title=NoError&oldid=175801','frack39':'esolangs.org/w/index.php?title=Frackit&oldid=154396','w39':'esolangs.org/w/index.php?title=%E1%BA%84&oldid=206989'}
 for k in labels:reg(k,'python',['-B','/tools/ivy50639a/'+k+'.py'],cases[k],refs[k])
