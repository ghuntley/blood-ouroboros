def tetanus(s):
 assert not s.startswith('!')
 return '(?s)^!(.+)\n\\1~\n!'+s
wrap={'tetanus':tetanus}
labels={'tetanus':['Tetanus','Local Scheme / QuickJS regex']}
def register(reg):
 reg('tetanus','qjs',['--std','--script','/tools/schemefifteen/tetanus.js'],[
 ('^(H.+)\n!\\1~\nHello, world!','Hello, world!'),
 ('^.(.+)\n\\1~\nabcd','bcdcdd'),
 ('^!(.)(.)\n\\2~\\1~\n!ab','ba'),
 ('a(b)\n!\\1~\nabab','b')],
 'esolangs.org/wiki/Tetanus')
