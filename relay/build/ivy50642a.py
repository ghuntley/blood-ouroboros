import json
D='__INSERT_TABLE__'
class Encoded(str):pass
def table(d,name):
    prefix={'dont42':'OUTPUT ','counter42':','}[name]
    return d.translate({i:prefix+str(i)+'\n' for i in range(128)})
def lines(s,k):
    assert s.isascii()
    t=Encoded(D.join(table(p,k) for p in s.split(D)))
    t.text=s
    return t
def dont(s):return lines(s,'dont42')
def counter(s):return lines(s,'counter42')
def world(t):
    s=t.text.replace('^','^^').replace('"','^"').replace('\n','^/')
    return 'foreach c "'+s+'" [prin "OUTPUT " print to integer! c]\n'
def xc(t):
    return '#include <stdio.h>\nint main(void) {\n  const char s[] = '+json.dumps(t.text)+';\n  for (int i=0; s[i] != 0; i++) printf(",%d\\n", s[i]);\n  return 0;\n}\n'
def lang(s):return 'say '+json.dumps(s)+' to the console.\n'
def superx(s):return '<xpp><xout>'+s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')+'</xout></xpp>\n'
wrap={'superx42':superx,'langlang42':lang,'xc42':xc,'counter42':counter,'world42':world,'dont42':dont}
labels={k:[n,d+' / CPython WASI'] for k,n,d in zip(wrap,['Superx++','Langlang','XC','Counterlang','world','Dont'],['Superx++ xout, eval and string operations','Langlang console, calculator and reverse operations','XC channel rendezvous and indexed character loops','Counterlang counter and jump machine','World series traversal and integer conversion','Dont prefix arithmetic and line prohibition'])}
refs=dict(zip(wrap,['xplusplus.sourceforge.net/Lex/xout.htm','esolangs.org/w/index.php?title=Langlang&oldid=101081','pldb.io/concepts/xc.html','esolangs.org/w/index.php?title=Counterlang&oldid=150728','github.com/Geomol/World/blob/master/cortex.w','esolangs.org/w/index.php?title=Dont&oldid=124507']))
def calc(op):return '<xpp><xout><eval><parm type="string" name="x">Word</parm><expr>'+op+'(x)</expr></eval></xout></xpp>'
controls={
'superx42':[(superx('a&b<>'),'a&b<>'),(calc('reverse'),'droW'),(calc('len'),'4'),(calc('upper'),'WORD')],
'langlang42':[(lang('hi'),'hi'),('get input, reverse it and say it to the console.\nabc','cba'),('calculate input, say it.\n6*7','42')],
'xc42':[(xc(counter('A!')),',65\n,33\n'),('#include <stdio.h>\nint main(void) {int x; chan c; par { c <: 42; c :> x; } printf("%d",x);return 0;}','42'),('#include <stdio.h>\nint main(void) {int a; chan b; par { b :> a; b <: 65; } printf("%c",a);return 0;}','A')],
'counter42':[('count a\na21\naa\n.a','42'),('!3\n,66\n,65\n:\n,67','A'),('count z\nz5\nz-2\n.z','3'),(counter('Hello'),'Hello')],
'world42':[(world(dont('Ab')),'OUTPUT 65\nOUTPUT 98\n'),('foreach x "ab" [print x]','a\nb\n'),('foreach y "AZ" [prin to integer! y]','6590')],
'dont42':[('OUTPUT SUB 70 5','A'),('DONT 3 OUTPUT ADD 3 68\nOUTPUT 72','H'),('OUTPUT ADD 30 ADD 10 2','*'),(dont('Hello'),'Hello')]}
negative=dict(zip(wrap,['<xpp><bad/></xpp>','the end.','int main(void){par{x :> y;}return 0;}','.missing','foreach x "a" [print y]','OUTPUT ADD 1']))
def register(reg):
 for k in wrap:reg(k,'python',['-B','/tools/ivy50642a.py',k],controls[k],refs[k])
