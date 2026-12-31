import json
D='__INSERT_TABLE__'
def letter(n):
 if not n:return ';N;P'
 a,b=divmod(n-1,14)
 return ';N;'+'~'*a+'-'*b+'>;P'
codes=[letter(i) for i in range(128)]
def numeric(s):return ''.join(map(codes.__getitem__,s.encode('ascii')))
class Src(str):pass
def ddd(s):
 assert s.endswith('\n') and '"' not in s and '\r' not in s
 return ''.join('lg "'+x+'"\n' for x in s[:-1].split('\n'))+'end\n'
def xd(s):
 t=Src('<html><body><pre>'+D.join(map(numeric,s.split(D)))+'</pre></body></html>')
 t.raw=s
 return t
def big(s):
 t=Src('service { html Result = '+s+'; session Relay() { exit Result; } }\n')
 t.raw=s.raw
 return t
def pcn(s):
 a,b=s.split('<pre>')
 _,z=b.split('</pre>')
 return 'main(argc,argv,exit_code) {; table = {'+','.join(map(json.dumps,codes))+'}, stdio:printf("%s",{'+json.dumps(a+'<pre>')+'},f), emit('+json.dumps(s.raw)+',table,0), stdio:printf("%s",{'+json.dumps('</pre>'+z)+'},g), exit_code = 0 }\nemit(s,t,i) {? s[i] > 0 -> {; stdio:printf("%s",{t[s[i]]},d), emit(s,t,i+1) }, s[i] == 0 -> done = 1 }\n'
def pop(s):
 return '"'+s.replace('↑','↑↑').replace('"','↑"').replace('\n','↑J')+'" /print\n'
def vox(s):return '<DIALOG><STEP NAME="init"><PROMPT>'+s.replace('&','&amp;').replace('<','&lt;').replace('↑','&#8593;')+'</PROMPT></STEP></DIALOG>\n'
def cdn(s):
 assert s.endswith('\n')
 return 'P21_23('+json.dumps(s[:-1])+')\n'
wrap={'ddd43':ddd,'xd43':xd,'bwig43':big,'pcn43':pcn,'poplr43':pop,'vox43':vox,'cdn43':cdn}
labels={
 'ddd43':['Dddedededde','Command shell with directory navigation, lg and termination / CPython WASI'],
 'xd43':['X-D','Smiley machine with addressable cells, arithmetic and loops / CPython WASI'],
 'bwig43':['Bigwig Programming Language','Bigwig service and HTML session interpreter / CPython WASI'],
 'pcn43':['PCN','Program Composition Notation guarded and sequential procedures / CPython WASI'],
 'poplr43':['Poplar','Xerox Poplar string and list expressions / CPython WASI'],
 'vox43':['VoxML','Motorola VoxML step interpreter and prompt transcript / CPython WASI'],
 'cdn43':['Countdown','Countdown six command interactive machine / CPython WASI']}
refs={'ddd43':'esolangs.org/w/index.php?title=Dddedededde&oldid=208538','xd43':'esolangs.org/w/index.php?title=X-D&oldid=33709','bwig43':'studwww.itu.dk/~brabrand/bigwig.pdf','pcn43':'ftp.mcs.anl.gov/pub/tech_reports/reports/ANL9132.pdf','poplr43':'softwarepreservation.computerhistory.org/poplar/doc/Morris_Schmidt-Poplar_Language_Manual-1978_12_01.pdf','vox43':'patents.google.com/patent/US6269336B1/en','cdn43':'esolangs.org/w/index.php?title=Countdown&oldid=91582'}
def dialog(a,b=''):return '<DIALOG><STEP NAME="init">'+a+'</STEP>'+b+'</DIALOG>'
def service(body):return 'service { html Result = <html><pre><[item]></pre></html>; session Relay() { '+body+' } }'
def main(code):return 'main(argc,argv,exit_code) {; '+code+', exit_code = 0 }'
tests={
 'ddd43':[('go Users\ngo User\nlg','Desktop\nDocuments\n'),('go Users\ngo !\nlg','Users\n'),('lg "before"\nend\nlg "after"','before\n')],
 'xd43':[(';~~~~> ;-> ;P',';'),(';-----> ;) ;< ;( ;P',chr(0)),(';~~~~~>;~~<;P','*'),(';~~~~>;D;------>;|;P','9')],
 'bwig43':[(service('string s = "x"; exit Result<[item=s + s];'),'<html><pre>xx</pre></html>'),(service('exit Result<[item="a" + "b"];'),'<html><pre>ab</pre></html>'),(service('exit Result<[item="A&B"];'),'<html><pre>A&amp;B</pre></html>')],
 'pcn43':[(main('x = 6, stdio:printf("%d",{x*7},d)'),'42'),(main('t = {"a","b"}, stdio:printf("%s",{t[1]},d)'),'b'),(main('{? 1 > 2 -> stdio:printf("bad",{},d), 1 == 1 -> stdio:printf("ok",{},d)}'),'ok')],
 'poplr43':[('["beta","alpha"]/sort/1/print','alpha'),('"ab" "cd"/length/print','4'),('6+7/print','13'),(pop('a"b\n'),'a"b\n')],
 'vox43':[(dialog('<INPUT TYPE="hidden" NAME="drink" VALUE="tea"/><PROMPT><VALUE NAME="drink"/>!</PROMPT>'),'tea!'),(dialog('<INPUT TYPE="none" NEXT="#b"/>','<STEP NAME="b"><PROMPT>B</PROMPT></STEP>'),'B'),(dialog('<INPUT TYPE="hidden" NAME="n" VALUE="2"/><SWITCH FIELD="n"><CASE VALUE="2" NEXT="#two"/></SWITCH>','<STEP NAME="two"><PROMPT>yes</PROMPT></STEP>'),'yes')],
 'cdn43':[('MullBull(6,7)','42\n'),('LTTS(17)\npop()','17\n'),('TPT()\nh()','4\nHello World!\n'),(cdn('hello\n'),'hello\n')]}
bad={'ddd43':'go missing','xd43':';(','bwig43':service('exit Result;'),'pcn43':main('x = 1, x = 2'),'poplr43':'["a"]/2/print','vox43':dialog('<INPUT TYPE="none" NEXT="#no"/>'),'cdn43':'MullBull(1)'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/arc53843a/go.py',k],tests[k],refs[k])
