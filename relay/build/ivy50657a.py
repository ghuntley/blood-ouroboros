import json
D='__INSERT_TABLE__'
def table(s):
    return s.translate({i:f'cout {i} ' for i in range(128)})
class Program(str):pass
def roco(s):
    assert s.isascii()
    x=Program(D.join(table(t) for t in s.split(D))+'ac')
    x.payload=s
    return x
def quote(s):
    return json.dumps(s).replace('$',r'\u0024').replace('[',r'\u005b').replace('{',r'\u007b').replace('}',r'\u007d')
def obj(s,d,tail):
    pairs=' '.join(quote(k)+' '+quote(v) for k,v in d.items())
    return ('snit::type Encoder {\n method convert {x} {\n  puts -nonewline [string map [list '+pairs+'] $x]\n  puts -nonewline '+quote(tail)+'\n }\n}\nEncoder e\ne convert '+quote(s)+'\n')
def snit(x):
    if not isinstance(x,Program):return obj(x,{},'')
    s=x.payload
    # Use an unoccupied printable marker in the input alphabet.
    marker=next((chr(i) for i in range(33,127) if chr(i) not in s and not chr(i).isalnum()),None)
    if marker:s=s.replace('\\',marker)
    chars=sorted(set(s+'0123456789abcdefXABCDEFGHIJKLMNOPQRSTUVWXYZ'))
    return obj(s,{c:table('\\' if c==marker else c) for c in chars},'ac')
def tamil(s):
    return 'முதன்மை என்பதின் வகை எண் பணி {{\n'+s+'\nமுதன்மை = 0;\n}};\n'
def uyir(x):
    return tamil('( '+json.dumps(x).replace('#',r'\u0023')+') என்பதை திரை.இடு;')
def pl(s):
    return '#language "lang/plush/0"\n'+s+'\n'
def plush(x):
    assert x.endswith('\n')
    return pl('print('+json.dumps(x[:-1],ensure_ascii=False)+');')
wrap={'uyir57':uyir,'plush57':plush,'snit57':snit,'roco57':roco}
info={
'plush57':('Plush','github.com/zetavm/zetavm/blob/master/docs/plush_guide.md','ZetaVM variables, int32 operations and typeof',[
 (pl('var a = 6;\nprint(a*7);'),'42\n'),(pl('print(typeof 3);'),'int32\n'),(pl('print(2147483647+1);'),'-2147483648\n')],pl('print(unknown);')),
'uyir57':('உயிர்/Uyir','rosettacode.org/wiki/Category:உயிர்/Uyir?oldid=250049','Tamil entry routine, integer variables and output',[
 (uyir('வணக்கம்'),'வணக்கம்'),(tamil('(4*7) என்பதை திரை.இடு;'),'28'),(tamil('எ இன் வகை எண்{$5} = 6;\n(எ+2) என்பதை திரை.இடு;'),'8')],tamil('(எ) என்பதை திரை.இடு;')),
'snit57':('Snit','manpages.ubuntu.com/manpages/jammy/en/man3/snit.3tcl.html','Snit types, methods and Tcl string mapping',[
 (obj('abba',{'a':'xy','b':'z'},'!'),'xyzzxy!'),(obj('Hello',{'l':''},''),'Heo'),(obj('bc',{'b':'c','c':'b'},''),'cb')],obj('x',{},'').replace('e convert','e nope')),
'roco57':('Roco','lodev.org/esolangs/roco/roco.txt','Roco 20071014 coroutine execution',[
 ('co A{cout 72 yi ro cout 105 yi ro} yi A yi A ac','Hi'),('co A{add [0] 4 2 ac} ca A iout [0] ac','6'),('set [1] 66 cout [1] ac','B')],'yi missing')}
labels={k:[v[0],v[2]+' / CPython WASI'] for k,v in info.items()}
def register(reg):
 for k,(name,ref,desc,tests,negative) in info.items():
    reg(k,'python',['-B','/tools/ivy50657a.py',k],tests,ref)
