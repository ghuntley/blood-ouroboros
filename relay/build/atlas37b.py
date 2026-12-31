def slet(s):
    import re
    chunks=re.split('(['+re.escape(''.join(map(chr,(34,92,9,10,13))))+'])',s)
    return ' '.join(('put-char '+str(ord(t)) if i%2 else 'for "' + t + '" i do put-char latter i all') for i,t in enumerate(chunks) if t)+'\n'
wrap={'slet3':slet}
labels={'slet3':['SLet 3','Local SLet 3 prefix lambda and fraction interpreter / CPython WASI']}
tests=[
 ('for "Hello, world!" i do put-char latter i all','Hello, world!'),
 ('let a 2 let b 5 let f do let a multiply a b print a all call f call f','1050'),
 ('let a divide 12 8 print former a print latter a','32'),
 ('let s combine range 1 4 1 pack 1 pack 8 all print size s for s i do print i all','41238'),
 ('let a match 3 9 print former swap a print latter swap a','93'),
 ('let x 2 while x do print x let x add x opposite 1 all','21'),
 (slet('data "here"\\x\n'),'data "here"\\x\n')]
def register(reg):
    reg('slet3','python',['-B','/tools/atlas37b/slet.py'],tests,'esolangs.org/w/index.php?title=SLet_3&oldid=173735')
