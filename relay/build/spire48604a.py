import json,re
D='__INSERT_TABLE__'
def six(s):
 assert s.isascii()
 return "'"+s.translate({k:'`%02x'%k for k in [*range(32),34,39,96,127]})+"' !"
def atle(s):return '@execute: True\n@print nolf: '+json.dumps(s)+'\n'
def aleph(s):
 assert '"' not in s and '\n' not in s
 return '`0`;"'+s[::-1].replace(D[::-1],D)+'";[.];'
def plain(s):
 assert s.startswith('`0`;"') and s.endswith('";[.];')
 return 'To run:\nStart up.\nPut 34 into a number.\nPut "'+s[5:-6][::-1].replace(D[::-1],D)+'" into a string.\nReverse the string.\nWrite "`0`;" then the number\'s target then the string then the number\'s target then ";[.];" to stdout.\nShut down.\n'
def bytecodes(s):return ''.join(str(ord(c))+',' for c in s)
def zowm(s):
 assert s.isascii() and s.count(D)==1
 prefix,suffix=s.split(D)
 assert prefix and suffix
 return 'print([256;'+bytecodes(prefix)+D+bytecodes(suffix)[:-1]+']);\n'
def minc(s):
 a,b=s.split(D)
 alphabet=','.join(json.dumps(chr(i)) for i in range(48,103))
 return 'abc = {'+alphabet+'}\ns = "'+D+'"\nprintf("%s", "'+a+'")\nfor (i = 0; i < len(s); i += 1) {\nprintf("%d,", index(abc,s[i])+48)\n}\nprintf("%s", '+json.dumps(b)+')\n'
wrap={'atle':atle,'plaineng04':plain,'alephzero':aleph,'sixseven':six,'minc':minc,'zowm':zowm}
labels={k:[name,desc+' subset / '+('QuickJS' if k=='minc' else 'CPython WASI')] for k,name,desc in [
 ('atle','Atle','Execution gates, arithmetic and conditional commands'),
 ('plaineng04','Plain English','CAL-4700 strings, arithmetic and console commands'),
 ('alephzero','Aleph-ZERO','Numeric stack, ASCII strings and output loops'),
 ('sixseven','Six seven','Stack arithmetic, literals and hash table'),
 ('minc','MINC','RTcmix score expressions, array indexing and counted loops'),
 ('zowm','Zowm','Natural numbers, radix arrays and indexing')]}
refs=['esolangs.org/w/index.php?title=Atle&oldid=205576','rosettacode.org/wiki/Category:Plain_English','esolangs.org/w/index.php?title=Aleph-ZERO&oldid=128334','esolangs.org/w/index.php?title=Six_seven&oldid=200055','rtcmix.org/reference/scorefile/Minc.html','esolangs.org/w/index.php?title=Zowm&oldid=163475']
tests={
 'atle':[('@execute: True\n@var x=8\n@var y=4\n@mul x,y,z\n@print: z\n','32\n'),('@execute: True\n@var k=2\n@if k==3\n@print: 8\n@else\n@print nolf: k\n','2'),(atle('Ab CD\n'),'Ab CD\n')],
 'plaineng04':[('To run:\nPut "wy" into a string.\nReverse the string.\nWrite the string then "!" to the console.\n','yw!\n'),('To run:\nPut 68 into a number.\nSubtract 2 from the number.\nWrite the number\'s target to stdout.\n','B'),('To run:\nPut "Q" into a string.\nWrite the string\'s length to the console.\n','1\n')],
 'alephzero':[('`5`;`6`;乘;:;','30'),('"AB";反;..;','AB'),('`65`;增;.;','B')],
 'sixseven':[('a 5 + 3 * !','45'),("'abc' 3 @ 3 $ !",'abc'),("'y`41' !",'yA')],
 'minc':[('a = 5\nprintf("%d", a*3+1)\n','16'),('s = "abc"\nfor (i = 0; i < len(s); i += 1) {\nprintf("%s!",s[i])\n}\n','a!b!c!'),('abc = {"f", "x"}\nprintf("%d", index(abc,"x"))\n','1')],
 'zowm':[('let x = 72;\nlet y = 105;\nprint(x*256+y);\n','Hi'),('let a = [256; 65,66];\nprint(a[256;0]);\n','B'),('print([10;6,7]);\n','C')]}
bad=dict(atle='@print: 1',plaineng04='To run:\nReverse the unknown.',alephzero='.;',sixseven='!',minc='v = (',zowm='print(x);')
def register(reg):
 for k,url in zip(labels,refs):
  vm,args=('qjs',['--std','--script','/tools/spire48604a/minc.js']) if k=='minc' else ('python',['-B','/tools/spire48604a/run.py',k])
  reg(k,vm,args,tests[k],url)
