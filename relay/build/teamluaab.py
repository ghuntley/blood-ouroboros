def prog(s):
 return 'HAI 1.3\n\n'+s+'\nKTHXBYE\n'
def lolscript(s):
 assert s.endswith('\n')
 def quote(chunk):
  return ''.join(chr(c) if 32<=c<127 and c not in (34,37,92,123,125,58,87,70,73,66,89) else '\\%03d'%c for c in chunk.encode())
 text='__INSERT_TABLE__'.join(map(quote,s[:-1].split('__INSERT_TABLE__')))
 return prog('ONLY! I HAS A msg ITZ "'+text+'"\nVISIBLE (YR msg)')
wrap={'lolscript':lolscript}
labels={'lolscript':['LOLSCRIPT','MemeFlavor/LOLSCRIPT']}
def register(reg):
 reg('lolscript','lua',['/tools/teamluaab/lolscript.lua'],[(prog('ONLY! I HAS A n ITZ 6\nPRODUKT OF n R 7\nVISIBLE (YR n)'),'42\n'),(prog('ONLY! I HAS A n ITZ CHECK WIN ORLY? 8 NAH ITZ 4\nVISIBLE (YR n)'),'8\n'),(lolscript('a "b" %\nc\n'),'a "b" %\nc\n')],'github.com/MemeFlavor/LOLSCRIPT')
