def esobasic(s):
 assert s.endswith('\n') and '\r' not in s
 return 'PRINT '+s[:-1].replace('\n','\nPRINT ')+'\nEND\n'
wrap={'esobasic':esobasic}
labels={'esobasic':['EsoBASIC','EsoBASIC command interpreter on QuickJS']}
def register(reg):
 reg('esobasic','qjs',['--std','--script','/tools/nova48a.js'],[
 ('LET a\nLET += a\nLET += a\nPRINTVAR a\nLET -= a\nIF a\nGOTO 4\nEND','2\n1\n'),
 ('LET n\nIF n\nPRINT skipped\nPRINT taken\nEND','taken\n'),
 ('GOTO 3\nPRINT skip\nPRINT  keep\nEND',' keep\n')],'esolangs.org/w/index.php?title=EsoBASIC&oldid=109211')
negative='GOTO 0'
