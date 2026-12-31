import json
D='__INSERT_TABLE__'
class Source(str):pass
def table(d,name):
 fmt={'hard42':'putc [%d]\n','vd42':'OUT<-%d^0^0\n'}[name]
 return d.translate({i:fmt%i for i in range(256)})
def packed(s,k,head='',tail=''):
 assert all(ord(c)<256 for c in s)
 obj=Source(head+D.join(table(t,k) for t in s.split(D))+tail)
 obj.data=s
 return obj
def vd(s):return packed(s.encode().decode('latin1'),'vd42')
def my(t):
 return 'quote [myfront]:\n    for c in u'+json.dumps(t.data)+':\n        print "OUT<-%d^0^0" % ord(c)\n'
pre=''.join(f'add [{i}] {i}\n' for i in range(128))
def hard(s):return packed(s,'hard42',pre,'halt\n')
jhhead='extern fn puts(s: *u8) -> i32;\nextern fn printf(fmt: *u8, v: i32) -> i32;\nfn main_jhyy() -> i32 {\n'
def jh(t):
 return jhhead+'puts('+json.dumps(pre[:-1])+');\nlet s: *u8 = '+json.dumps(t.data)+';\nlet mut i: i32 = 0;\nwhile s[i] != 0 {\n    printf("putc [%d]\\n", s[i] as i32);\n    i = i + 1;\n}\nputs("halt");\n0\n}\n'
def ness(s):
 return 'function main()\nmarker m\nm := '+json.dumps(s).replace("'",r'\u0027')+'\nreturn m\nend function\n'
def wfl(s):
 assert s.endswith('\n')
 return 'BEGIN JOB DEMO;\n'+''.join('DISPLAY "'+x.replace('"','""')+'";\n' for x in s[:-1].split('\n'))+'END JOB.\n'
def net(s):
 assert '$(' not in s and '%}' not in s and s.endswith('\n')
 return '%DEFINE {\nfirst = "'+s[0]+'"\n%}\n%HTML(run) {\n$(first)'+s[1:]+'%}\n'
wrap={'net42':net,'wfl42':wfl,'ness42':ness,'jhy42':jh,'hard42':hard,'myth42':my,'vd42':vd}
labels={k:[n,d+' / CPython WASI'] for k,n,d in zip(wrap,['Net.Data','WFL','Ness','JHYY','Hardasm','Mython','VD3'],['Net.Data macro variable expansion and HTML output','Work Flow Language string jobs and DISPLAY','Andrew Ness marker operations and function result','JHYY byte traversal, puts and formatted integers','Hardasm register arithmetic and conditional blocks','Mython staged quotation and character iteration','VD3 triple-add machine with computed jumps'])}
refs=dict(zip(wrap,['www.redbooks.ibm.com/redbooks/pdfs/sg246716.pdf#page=184','www.support.unisys.com/aseries/docs/ClearPath-MCP-20.0/86001500-511/section-000023741.html','www.cs.cmu.edu/~wjh/papers/nessextend.html','rosettacode.org/wiki/Category:JHYY?oldid=418526','esolangs.org/w/index.php?title=Hardasm&oldid=179834','mython.org/','esolangs.org/w/index.php?title=VD3&oldid=76415']))
def block(x):return 'BEGIN JOB A;\n'+x+'\nEND JOB.'
def mark(x):return 'function main()\nmarker m\nm := "abcd"\nreturn '+x+'\nend function'
controls={
'net42':[(net('hello\n'),'hello\n'),('%DEFINE {\na = "one"\nb = "two"\n%}\n%HTML(run) {\n$(b) + $(a)\n%}','two + one\n'),('%DEFINE {\na = "x"\n%}\n%HTML(run) {\n$(a)$(a)$(a)\n%}','xxx\n')],
'wfl42':[(wfl('abc\n"ok"\n'),'abc\n"ok"\n'),(block('STRING X;\nX := "hi";\nDISPLAY X & X;'),'hihi\n'),(block('DISPLAY "x" & "y";'),'xy\n')],
'ness42':[(mark('next(start(m))'),'a'),(mark('next(next(start(m)))'),'b'),(mark('extent(start(m), next(next(start(m))))'),'ab'),(ness('hi\n'),'hi\n')],
'jhy42':[(jhhead+'puts("Hi");\n0\n}','Hi\n'),(jhhead+'let s: *u8 = "AB";\nlet mut i: i32 = 0;\nwhile s[i] != 0 {\n printf("%d,", s[i] as i32);\n i = i + 1;\n}\n0\n}','65,66,'),(jh(hard('A')),str(hard('A')))],
'hard42':[('add [1] 6\nmul [1] 7\nwrite [1]\nhalt','42'),("move [0] 'B'\nsub [0] 1\nputc [0]\nhalt",'A'),('if [0]\nwrite [0]\nendif\nadd [1] 3\nwrite [1]','3'),(hard('az'),'az')],
'myth42':[('print "end"\nquote [myfront]:\n    print "start"','start\nend\n'),(my(vd('A')),'OUT<-65^0^0\n'),('quote [myfront]:\n    for c in "az":\n        print "%d" % ord(c)','97\n122\n')],
'vd42':[('A<-10^20^30\nOUT<-A^2^3','A'),('PC<-2^0^0\nOUT<-66^0^0\nOUT<-67^0^0','C'),('OUT<-75^-5^-2','D'),(vd('a\n'),'a\n')]}
negative=dict(zip(wrap,['%DEFINE {\n%}\n%HTML(run) {\n$(bad)\n%}',block('DISPLAY X;'),mark('bad(m)'),jhhead+'missing;\n0\n}','bogus [1]','quote [other]:\n    print "bad"','X<-0^1^0']))
def register(reg):
 for k in wrap:reg(k,'python',['-B','/tools/spr52042a.py',k],controls[k],refs[k])
