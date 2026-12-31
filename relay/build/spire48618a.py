import json,re
def gri(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in '"\\\r\n')
 return 'show "' + s[:-1] + '"\n'
def wm(s):
 a=json.dumps(s)
 return 'extern function main(){Dialogs.alert('+a+');}\n'
def tsaf(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in ':~\n')
 return '3189:3338:'+s[:-1].replace(' ','~')+'\n3069:3338:0\n5828:3338\n'
def keta(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'p'+json.dumps(s[:-1])+'\n'
def nop(s):
 return ''.join(str(ord(t))+'.' if len(t)==1 else '1$('+t+'")'+chr(96) for t in re.split(r'''([();^"'~:\\\n])''',s) if t)+'\n'
def xbs(s):
 assert not re.search(r'%[sqaul]',s)
 assert not any(c in s for c in [chr(92),chr(39)])
 payload=s.replace('"','%s').replace(chr(10),r'\n')
 return "log(string.format('"+payload+"',string.byte(34))); "+chr(10)
wrap=dict(gri=gri,wmlscript=wm,tsaf=tsaf,xbs=xbs,keta=keta,nopzero=nop)
labels={
'gri':['Gri','Gri show, scalar assignments and RPN subset / CPython WASI'],
'wmlscript':['WMLScript','WMLScript main, scalar expressions and Dialogs alert capture / CPython WASI'],
'tsaf':['Tsaf','Tsaf dual typed tape and accumulator interpreter / CPython WASI'],
'xbs':['XBS','XBS binding, expression and string library subset / CPython WASI'],
'keta':['Keta','Keta explicit print monads and blocked dyads / CPython WASI'],
'nopzero':['0(nop^)','0(nop^) pad, string slots, arithmetic and ASCII subset / CPython WASI']}
refs={'gri':'gri.sourceforge.net','wmlscript':'www.wapforum.org/what/technical/SPEC-WMLScript-19991104.pdf','xbs':'github.com/FIREYAUTO/XBS','tsaf':'esolangs.org/w/index.php?title=Tsaf&oldid=96873','keta':'esolangs.org/w/index.php?title=Keta&oldid=191778','nopzero':'esolangs.org/w/index.php?title=0(nop%5E)&oldid=65076'}
controls={
'gri':[('.x. = 6\n.x. *= 7\nshow .x.','42\n'),('.a. = { rpn 7 3 - 2 * }\nshow "x=" .a. ...','x=8'),('show "Hi" ...\nshow 3','Hi3\n')],
'wmlscript':[('extern function main(){var x=6;Dialogs.alert(x*7);}','42'),('extern function main(){var x="sample";Dialogs.alert(String.charAt(x,2));}','m'),('extern function main(){Dialogs.alert(String.subString("abcd",1,2));}','bc')],
'xbs':[('set x=6;log(x*7);','42'),('set s="ab";log(string.reverse(s),string.byte(67));','baC'),("log(string.lower('HELLO'));",'hello')],
'tsaf':[('2870:6\n3241:7\n5828:3188','42\n'),('3110:8\n3189:3338:Hi~there\n3069:3338:8\n2985:!\n5828:3338','Hi there!\n'),('3189:3188:14\n3069:3188:0\n3221:8\n5828:3188','6\n')],
'keta':[('p[6*7]','42\n'),('p!"bingo"','5\n'),('pt"abc"\npT"abc"','c\na\n')],
'nopzero':[('6 7*.','*'),('1$(Hello")'+chr(96),'Hello'),('65$.1+.','AB')]}
bad={'gri':'show .absent.','wmlscript':'extern function main(){Dialogs.alert(missing);}','tsaf':'3110:256','xbs':'log(unknown);','keta':'p[4+]','nopzero':'1+'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/spire48618a/run.py',k],controls[k],refs[k])
