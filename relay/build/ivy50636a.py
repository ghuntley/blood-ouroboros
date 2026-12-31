from json import dumps
import arc49736a
def quests(s):
 assert isinstance(s,arc49736a.Encoded) and s.isascii() and s.replace('_','').isalnum()
 t=arc49736a.Encoded('p('+s+') >(0)')
 t.origin=s.origin
 return t
def umka(s):
 return arc49736a.umka(s).replace(' for i :=',' printf("p(")\n for i :=').replace(' }\n}\n',' }\n printf(") >(0)")\n}\n')
def bmethod(s):
 return 'MACHINE Relay OPERATIONS result <-- readout = result := '+dumps(s)+" END\n"
def overpass(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '\t' not in s
 return '[out:csv(text;false)];make row text='+dumps(s[:-1])+';out;\n'
def last(s):
 return '> 0 [print] ['+s.translate({ord(c):chr(92)+c for c in '[]{}\\'})+']\n'
def lao(s):
 assert ')为什么？' not in s
 return 'ໃະແຶ(AY,'+s+')'+'为什么？'*8+'AY\n'
def nstr(s):
 return '~/dev/stdout/write/ln('+dumps(s.removesuffix('\n'))+');\n'
wrap=dict(quests36=quests,bformal36=bmethod,lastaction36=last,overpass36=overpass,laozh36=lao,nonstraight36=nstr)
labels={k:[name,desc+' subset / CPython WASI'] for k,name,desc in [
 ('quests36','Quests','Questa deque, arithmetic, zero branches and output'),
 ('laozh36','Translated 中文/None1','Lao command variables, length and Chinese output'),
 ('nonstraight36','Nonstraightforward','SYSROOT, scalar declarations and conditional clauses'),
 ('bformal36','B (Formal Method)','ProB operation result, strings and integer expressions'),
 ('lastaction36','←THE LAST ACTION LANGUAGE→','Typed variables, prefix evaluation and immediate events'),
 ('overpass36','OverpassQL','Offline derived element make, evaluators and CSV projection')]}
tests={
 'quests36':[('p(5) p(2) inc(1) sw() >(0) >(1)','62'),('p(3) dec(0,3) dec(0,3) >(0)','1'),('p(X) p(0) dec(0,4) p(Y) >(0) >(1)','0X')],
 'laozh36':[(lao('x,y'),'x,y'),('ໃະແຶ(AY,hey)ອແອ AY','3'),('ໃະແຶ(AY,ab)"_酒吧_','abM\n')],
 'bformal36':[('MACHINE Math OPERATIONS ans <-- value = ans := 6 * 7 END','42'),('MACHINE Test OPERATIONS out <-- doit = out := rev("abc") END','cba'),('MACHINE T OPERATIONS xx <-- calc = xx := size("hello") END','5')],
 'nonstraight36':[('variable x = 7;\n~/dev/stdout/write/ln(x * 6);','42\n'),('immutable constant name = "ab";\n~/dev/stdout/write/ln(name .. "c");','abc\n'),('stipulate that the provision 2 === 3 qualifies { ~/dev/stdout/write/ln(7); } otherwise { ~/dev/stdout/write/ln(~/dev/zero); }','0\n')],
 'overpass36':[('[out:csv(n;false)];make demo n=5*8;out;','40\n'),('[out:csv(b,a)];make row a=1,b=2;out;','b\ta\n2\t1\n'),('[out:csv(title;false)];make item title="blue"+"sky";out;','bluesky\n')],
 'lastaction36':[('$ [Foo] * + 2 5 3 > 0 [print] Foo','21'),('$ [n] 5 $ [n] - n 2 > 0 [print] n','3'),('$ [x] [be bop] > 0 [print] x','be bop')]}
bad=dict(quests36='>(0)',laozh36='ອແອ AY',bformal36='MACHINE T OPERATIONS xx <-- calc = yy := 9 END',nonstraight36='constant x = 2;\nx = 3;',overpass36='[out:csv(n)];make t n=;out;',lastaction36='$ [Foo] 5 $ [Foo] [oops]')
refs=dict(quests36=168676,laozh36=171959,lastaction36=191812,nonstraight36=198582,bformal36='prob.hhu.de/summary-of-b-syntax/',overpass36='wiki.openstreetmap.org/w/index.php?oldid=3100151')
def register(reg):
 for k in labels:
  ref=refs[k]
  if type(ref)==int:ref='esolangs.org/w/index.php?oldid='+str(ref)
  reg(k,'python',['-B','/tools/ivy50636a/run.py',k],tests[k],ref)
