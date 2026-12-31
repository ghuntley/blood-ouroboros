from json import dumps
def tech(s):return 'write '+dumps(s)+' in notepad\n'
def aime(s):return 'o_text('+dumps(s)+');\n'
def pasm(s):return '.pcc_sub :main main:\nprint '+dumps(s)+'\nend\n'
def nand(s):
 assert not any(c in s for c in ' \r\n\t')
 return 'f t '+s+' f f f f\n'
def rd(s):
 assert s.isascii()
 return 'main:'+dumps(s).replace(' ',r'\0040')+'.'
def gs(s):
 assert s.isascii() and '\0' not in s
 return '"'+s.replace('"','"s'+'a'*34+'"')+'"srk<h>\n'
wrap={'techscam':tech,'aime':aime,'parrotpasm':pasm,'nandarin':nand,'redivider':rd,'gstackl':gs}
langs={'techscam':('Tech Support Scam','English commands, variables, labels and comparisons','esolangs.org/w/index.php?title=Tech_Support_Scam&oldid=192665'),
'aime':('Aime','Aime procedural statements, typed declarations and loops','aime-embedded.sourceforge.net/aime/Aime-At-A-Glance.html'),
'parrotpasm':('Parrot','Parrot assembly integer and string registers, arithmetic and branching','github.com/parrot/parrot/blob/master/docs/pdds/draft/pdd06_pasm.pod'),
'nandarin':('Nandarin','Word-based NAND interpreter with bidirectional jumps','esolangs.org/w/index.php?title=Nandarin&oldid=56965'),
'redivider':('Redivider','Parser-combinator subset with named parsers and concatenation','esolangs.org/w/index.php?title=Redivider&oldid=156501'),
'gstackl':('GstackL','Byte stack, string mode, reversal and output loops','esolangs.org/w/index.php?title=GstackL&oldid=208624')}
labels={k:[a,b+' / CPython WASI'] for k,(a,b,r) in langs.items()}
tests={
 'techscam':[('put 6 in the file x\nput x times 7 in file y\nwrite y in notepad','42'),('put 3 in file n\nmake a file called a\nwrite n in notepad\nput n minus 1 in file n\nis n is more than 0?\ngo to where a is','321')],
 'aime':[('integer x; x = 1; while (x <= 4) {o_integer(x);x = x + 1;}','1234'),('text t; t="aime";o_(t,":",length(t)*2);','aime:8')],
 'parrotpasm':[('set I1, 6\nmul I1, I1, 7\nprint I1\nend','42'),('set I0, 1\na:\nprint I0\ninc I0\nlt I0, 4, a\nend','123')],
 'nandarin':[('t x f f f x result f f f f','result'),('f f f t skip t f t wrong skip f t right f f f f','right')],
 'redivider':[('main:x+"!"+x. x:"a"+"b".','ab!ab'),('p:("first"|"last")+"?".','first?')],
 'gstackl':[('"abc"thhh','ccb'),('"987"<h>','789'),('s'+'a'*65+'thh','AA')]}
bad={'techscam':'write unknown in notepad','aime':'o_integer(z);','parrotpasm':'print I4','nandarin':'t var','redivider':'main:x.','gstackl':'"unterminated'}
def register(reg):
 for k,(_,_,ref) in langs.items():
  val='hello-' if k=='nandarin' else 'Test: "abc"\\\n'
  reg(k,'python',['-B','/tools/spire48651a/machine.py',k],tests[k]+[(wrap[k](val),val)],ref)
