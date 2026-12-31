import re
def staq(s):
 assert s.isascii()
 special={'"':'Q','\n':'L','\r':'R'}
 return '{Q&i,,,,,ii;x}{L&i,,i,;x}{R&iii,,i;x}'+''.join(special[p] if p in special else '"'+p+'"' for p in re.split('(["\r\n])',s) if p)
wrap={'staq':staq}
labels={'staq':['Staq','Scheme dual deque interpreter']}
def register(reg):
 reg('staq','qjs',['--std','--script','/tools/schemethirtyfive/staq.js'],[
 ('&iii[:d]','321'),
 ('&ii&t|ii:t|+:','22'),
 ('{uiii}&uq:','9'),
 ('&i&ii&iii$:@:s:','213'),
 ('&!i?i:','2'),
 (staq('hi"there\n\r'),'hi"there\n\r')],
 'esolangs.org/w/index.php?title=Staq&oldid=62322')
