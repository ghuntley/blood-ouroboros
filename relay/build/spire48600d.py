import re
def emit(s):
 assert not set(s).intersection('[]\r\n\t')
 return '-out = '+' '.join('-'+x.strip(' ') for x in re.findall('[^ ]+| ',s))+'\n'
wrap={'dashstring':emit}
labels={'dashstring':['-string','Dynamic string assignment and jump interpreter / CPython WASI']}
bad=[b'-out = [--x',b'-out = -x]']
def register(reg):
 reg('dashstring','python',['-B','/tools/spire48600d/main.py'],[
 ('-a = -3\n: count\n-out = a\n- -a\n! -halt a\n! -count\n: halt0','321'),
 ('-out = [--Layered] -Parsing','LayeredParsing'),
 ('-out = -Hello, - -world!','Hello, world!'),
 ('-a = -b\n-b = -live\n-out = [a]','live')],'esolangs.org/wiki/-string')
