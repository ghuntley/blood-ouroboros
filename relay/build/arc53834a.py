import json
D='__INSERT_TABLE__'
class Code(str):pass
def table(s):
 return s.translate({i:':%d '%i for i in range(128)})
start=''.join(('+%d '%i)*i for i in range(1,128))
def llec(s):
 assert s.isascii()
 t=Code(start+D.join(table(p) for p in s.split(D)));t.payload=s
 return t
def hum(s):
 assert '"' not in s
 t=Code('"'+s+'" deep bop baleep');t.payload=s.payload
 return t
def output(x):return 'S__-m__w('+json.dumps(x)+') do\n'
def sah(s):
 text=s.payload
 assert '\t' not in text and s.startswith('"'+start)
 return '$S__ do\n$s__t do\n$i__p do\n$i__c do\n$f__g do\n'+'''$f__v(i__x)
\t i__c$i__x do
do
'''+output('"'+start)+'s__t$'+json.dumps(text+'\t')+' do\n'+'''while(i__c.-9)
\t f__g$s__t-f__i(i__p) do
\t f__g(f__v) do
\t if(i__c.-9)
\t \t S__-m__w(":".i__c." ") do
\t do
\t i__p$i__p.1 do
do
'''+output('" deep bop baleep')
wrap={'llec34':llec,'humm34':hum,'sahu34':sah}
info={
 'llec34':('Llec','Indexed tape, indirect references, labels, conditional skips and cell output','esolangs.org/w/index.php?title=Llec&oldid=141302',[('+0 '*65+':0','A'),('+2 '*33+'"2+2 :2','B'),('+0 '*65+'+1 /L :0 -1 ?1=0 \\L :0','AA')],'/a \\bad'),
 'humm34':('Hummingmusic','Quoted stacks, direction, output cancellation and incrementer operations','esolangs.org/w/index.php?title=Hummingmusic&oldid=133002',[('"!dlroW" bop','World!'),('"hello" deep bop','hello'),('meedaboop meep moop baleep meep','moop'),('beep beep dun dup dee bop','4')],'dup'),
 'sahu34':('SaHuTOrEPoL','Typed bindings, stream calls, integer and string expressions, callbacks and loops','github.com/MinekPo1/SaHuTOrEPoL/tree/9a4eb654454df3d590b358009f07aba1fea0bebc',[('$S__ do\n'+output('hello!'),'hello!'),('$S__ do\n$i__a do\ni__a$39.3 do\nS__-m__w(i__a) do','42'),('$S__ do\n$i__ do\nwhile(i__.-3)\n\t S__-m__w(i__) do\n\t i__$i__.1 do\ndo','012'),(sah(hum(llec('Hi!'))),hum(llec('Hi!')))],'S__-m__w("bad") do')}
labels={k:[v[0],v[1]+' / CPython WASI'] for k,v in info.items()}
def register(reg):
 for k,(_,_,ref,tests,_) in info.items():reg(k,'python',['-B','/tools/arc53834a/run.py',k],tests,ref)
