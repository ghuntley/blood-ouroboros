import re,json
D='__INSERT_TABLE__'
def n(s):
 return ''.join('o'+str(x) for x in s.encode())
def a(s):
 return ''.join(' '+str(x) for x in s.encode())
nt={i:'o'+str(i) for i in range(128)}
ut={i:a(t) for i,t in nt.items()}
def enc(d,k):
 if k not in ('usera','mango16','n10'):return d
 assert d.isascii()
 return d.translate(ut if k=='usera' else nt)
def cfa(s):
 p,q=s.split(D)
 lut=','.join('[%d]="%s"'%(ord(x),a(n(x))) for x in '0123456789abcdefX')
 return 'int main() { char *s="'+D+'"; char *tab[128]={'+lut+'}; printf("%s","'+p+'"); for (i; strlen(s)) { printf("%s",tab[s[i]]); } printf("%s","'+q+'"); }\n'
def gast(s):
 assert s.endswith('\n') and s.count('\n')==1 and '@<' not in s
 return '#listix#\n  <main> //'+s
def v(s):
 assert s.endswith('\n') and '\x1b' not in s
 return 'i'+s[:-1]
wrap={'vdjm':v,'gastona':gast,'cforall':cfa,'usera':lambda s:'a'+D.join(map(a,s.split(D))),'mango16':lambda s:'xyz '+s+';\n\nxyz.out\nxyz.h','n10':lambda s:D.join(map(n,s.split(D)))}
names=['V (DJMcMayhem)','Gastona','C∀','USERA','Mango','N10']
refs=['github.com/DJMcMayhem/V/tree/0e3028c27c5bfbdedfad53572358b4aa5715bdf7','rosettacode.org/wiki/String_interpolation_(included)','cforall.uwaterloo.ca/features/','esolangs.org/w/index.php?title=USERA&oldid=105948','esolangs.org/w/index.php?title=Mango&oldid=178858','esolangs.org/w/index.php?title=N10&oldid=124145']
spec=['normal-mode buffer editing and implicit output','Listix interpolation and arithmetic','C∀ inferred index loops, character tables and formatted output','prefix arithmetic and ASCII display','indexed splits and memory operations','variables, arithmetic and output']
labels={k:[l,'Independent '+d+' / CPython WASI'] for k,l,d in zip(wrap,names,spec)}
controls={
'vdjm':[('éaÁcéc','acc\n'),('iabc\x1b0x','bc\n'),('iHello\x1bA!','Hello!\n'),('iword\x1byyp','word\nword\n')],
'gastona':[('#listix#\n<a> //word\n<main> //a @<a>','a word\n'),('#listix#\n<main>\n =, 3 + 7','10\n'),('#listix#\n<a> //abc\n<b> //@<a>!\n<main> //@<b>@<a>','abc!abc\n')],
'cforall':[('int main() { for (i; 4) { printf("%d",i); } }','0123'),('int main() { char *s="ca"; for (i; strlen(s)) { printf("%c",s[i]); } }','ca'),('int main() { char *m[4]={[3]="foo"}; printf("%s",m[3]); }','foo')],
'usera':[('a a+a 60 5 66','AB'),('a a-a 80 10','F'),('a a+a -1 +98 10','a\n')],
'mango16':[('xyz abc; def;\n\nxyz.0,1\nxyz.out\nxyz.+=a\nxyz.out\nxyz.h','defaf'),('abc cb; de;\n\nabc.del\nabc.out\nxyz.h'.replace('de;','de;\nxyz a;'),'de'),('aaa ab;\n\naaa.+=cd\naaa.out\naaa.h','cd')],
'n10':[('n6*7','42'),('v1w1z65o^1','A'),('o65+1n9-3','B6')]}
negative=dict(zip(wrap,['yQ','#listix#\n<main> //@<undefined>','int main() { bogus; }','a 300','abc a;\n\nabc.bad','n^7']))
def register(reg):
 for k,r in zip(wrap,refs):reg(k,'python',['-B','/tools/arc49716a/'+k+'.py'],controls[k],r)
