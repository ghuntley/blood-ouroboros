import json,re
def pro(s):
 assert s.endswith('\n') and not set('"#\r').intersection(s)
 return 'PROGRAM SHOW\nINCLUDE LIBRARY\nBEGIN\n'+''.join(' OUTPUT "'+x+'#C"\n' for x in s[:-1].split('\n'))+'END\n'
wrap={'promal':pro}
labels={'promal':['PROMAL','Independent integer scalar, constant, bounded FOR and OUTPUT subset / python WASI']}
negative='PROGRAM N\nBEGIN\n OUTPUT "#I",X\nEND'
controls=[('PROGRAM A\nWORD I\nBEGIN\n FOR I=1 TO 3\n  OUTPUT "#I",I\nEND', '123'), ('PROGRAM B\nCON A=7\nWORD Y\nBEGIN\n Y=6*A\n OUTPUT "#I#C",Y\nEND', '42\n'), ('PROGRAM T\nBEGIN\n OUTPUT "Hi"\nEND', 'Hi')]
def register(reg):reg('promal','python',['-B', '/tools/spire48616b/main.py'],controls,'en.wikipedia.org/wiki/PROMAL')
