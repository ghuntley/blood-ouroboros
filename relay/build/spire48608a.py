def basicer(s):
    assert s.endswith('\n') and '\r' not in s
    return ''.join('PRINT '+v+'\n' for v in s[:-1].split('\n'))
wrap={'basicer':basicer}
labels={'basicer':['BASICER','Numbered branching terminal and pixel interpreter / CPython WASI']}
negative={'basicer':('10 PRINT a\nPRINT b','mixed numbering')}
def register(reg):
    reg('basicer','python',['-B','/tools/spire48608a/main.py'],[
      ('10 PRINT hello\n20 GOTO 40\n30 PRINT fail\n40 PRINT world','hello\nworld\n'),
      ('PLOT 0 99 #FF0099\nPRINT 1\nCLEAR\nPRINT 2','2\n'),
      ('PRINT one\nGOTO 4\nPRINT skip\nPRINT done\nGOTO 8','one\ndone\n'),
      (basicer('A\n\n B\n'),'A\n\n B\n'),
    ],'esolangs.org/w/index.php?title=BASICER&oldid=95947')
