def encode(s):
 assert s.isascii() and s.endswith('\n')
 return ''.join('"'+line.replace('\\','\\\\').replace('"',r'\"')+'"O' for line in s[:-1].split('\n'))+'\n'
wrap={'hminusq':encode}
labels={'hminusq':['H - Q -','Independent H - Q - deterministic stack subset / Python WASI']}
negative='1 +'
def register(reg):
 reg('hminusq','python',['-B','/tools/nova53b/run.py'],[('6 7 * O','42\n'),('"abcabc" "b" "X" v O','aXcaXc\n'),('9 D * O','81\n'),('"7 5 +" 1 J O','12\n'),(encode('abc"def\\x\nZ\n'),'abc"def\\x\nZ\n')],'esolangs.org/w/index.php?title=H_-_Q_-&oldid=191843')
