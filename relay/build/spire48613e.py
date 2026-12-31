import json
def emit(s):
 assert s.endswith('\n')
 return ''.join('o <- '+json.dumps(l)+'\n' for l in s[:-1].split('\n'))
wrap={'secretiv':emit}
labels={'secretiv':['Secretiv','Examples-based Secretiv variables, ranged loops and arithmetic / CPython WASI']}
negative=('o <- n','KeyError')
def register(reg):
 reg('secretiv','python',['-B','/tools/spire48613e/main.py'],[
 ('`a 6\n`b 7\no <- a * b','42\n'),
 ('⟳i r(2, 5)\n    o <- i * "*"','**\n***\n****\n'),
 ('`s 0\n⟳k r(10)\n    `s s + k\no <- s','45\n'),
 ('o <- "cat", e" "\no <- "dog"','cat dog\n')],'esolangs.org/w/index.php?title=Secretiv&oldid=204268')
