import re
def mathgolf(s):
 assert not re.search(r'[^\x20-\x7e\n]',s)
 return 'n'.join('"'+p.replace('\\','\\\\').replace('"','\\"')+'"' for p in s.split('\n'))
wrap={'mathgolf':mathgolf}
labels={'mathgolf':['MathGolf','Scheme stack evaluator']}
def register(reg):
 reg('mathgolf','qjs',['--std','--script','/tools/schemefortyeight/mathgolf.js'],[
 ('67*','42'),
 ('"ABC"!x','cba'),
 ('"xyz"h','xyz3'),
 ('"z"q"v"','zv'),
 ('"A"$','65'),
 (mathgolf('hi"there\\\n'),'hi"there\\\n')],
 'github.com/maxbergmark/mathgolf')
