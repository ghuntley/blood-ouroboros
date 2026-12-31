import re
def stackstack(s):
 assert s.isascii()
 return ' '.join(str(ord(p))+' char print' if p in '"#$\r\n' else '"'+p+'" print' for p in re.split('(["#$\r\n])',s) if p)
wrap={'stackstack':stackstack}
labels={'stackstack':['Stackstack','Scheme term interpreter']}
def register(reg):
 reg('stackstack','qjs',['--std','--script','/tools/schemethirtyfour/stackstack.js'],[
 ('3 dup while dup print 1 - dup endwhile','321'),
 ('0 if "yes" else "no" endif print','no'),
 ('7 "x" store "x" retr 6 * tostring print','42'),
 ('"A" ascii 1 + char "ig" concat print','Big'),
 (stackstack('hi"there\n#$'),'hi"there\n#$')],
 'esolangs.org/w/index.php?title=Stackstack&oldid=79729')
