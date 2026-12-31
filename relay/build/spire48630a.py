import re
def musys(s):
 assert '"' not in s
 return '1"'+s+'" $\n'
def oneway(s):
 return 'push "'+s.replace('\\','\\\\').replace('\n','\\n')+'\nprint\n'
def control(s):
 assert s.isascii() and '\x1b' not in s
 return '\x07\x98'+s+'\x9c\x04\n'
def boi(s):
 return '@datboi(argybois){'+''.join(('putSmolBoi(%d);'%x[0]) if len(x)==1 else 'putBoi("'+x.decode()+'");' for x in re.findall(rb'[^\x00-\x1f"\\\x7f-\xff]+|.',s.encode(),re.S))+'}\n'
def point(s):
 assert s.isascii() and '\0' not in s
 return '(34).'.join('"'+t+'"[.]' if t else '' for t in s.split('"'))+' \n'
def wordless(s):
 assert s.endswith('\n')
 return 'print string '+re.sub(r'(?<!\S)(end|escape)(?!\S)',r'escape \1',s[:-1])+' end\n'
wrap={'point30':point,'wordless':wordless,'boi':boi,'control30':control,'oneway':oneway,'musys':musys}
meta={
'point30':('Point',170826,'Stack, integer and string scanning, nested loops', [('67*:','42'),('(4)[=:1-]','4321'),('2=+:','4'),('23~-.','\x01')],'[1'),
'wordless':('Wordless',53866,'Punctuation identifiers, decimal arithmetic, escaped strings', [('var 1# assign 10\nvar 2# assign 32\nprint 1# plus 2#','42\n'),('var ! assign string hi end\nprint ! concat string ! end','hi!\n'),('print string escape end escape escape end','end escape\n')],'var bad assign 1'),
'boi':('Boi',128726,'Integer declarations, arithmetic and byte I/O in datboi', [('@datboi(argybois){boi n = 6; putBoi(n*7);}','42'),('@datboi(argybois){smolboi i = 64; i=i+1; putSmolBoi(i);}','A'),('@datboi(argybois){putBoi("Hi");putSmolBoi(10);}','Hi\n')],'@foo(){}'),
'control30':('Control Character',75038,'Stack text expressions and shifts', [('\t\x9aA\t\x9aB\x0f\x07\x08','BA'),('\t\x9aa\t\x98banana\x9c\x0e\x07\x08','bnn'),('\x07\x98a\x1b\x9cb\x9c','a\x9cb')],'\x07\x08'),
'oneway':('ONE WAY',182711,'Two stacks, rationals, conditionals and typed operations', [('push 3\npush 1\ndivide\nrepr\nprint','1/3'),('push "abc\nflip\nsecond\n  len\n  repr\n  print','3'),('push 0.1\npush 0.2\nadd\npush 0.3\nequal\nif\n  push "yes\n  print','yes')],'pop'),
'musys':('MUSYS',81199,'Contemporary textual syntax, integer guards and arithmetic', [('A=2*3-6\n1 A["no"] "yes" $','yes'),('A=5\n1 A&1["odd"] $','odd'),('A=2 B=A+3\n1 B[A["both"]] $','both')],'1"error"')
}
labels={k:[v[0],v[2]+' subset / CPython WASI'] for k,v in meta.items()}
def register(reg):
 for k,(lang,rev,desc,cases,bad) in meta.items():
  reg(k,'python',['-B','/tools/spire48630a.py',k],cases,'esolangs.org/w/index.php?title='+lang.replace(' ','_')+'&oldid='+str(rev))
