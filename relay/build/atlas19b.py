def eror(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and not s[:-1].endswith('\\')
 return 'PRINT "'+s[:-1].replace('"','\\"')+'"\n'
wrap={'eror':eror}
labels={'eror':['Eror','Original error-directed machine / CPython WASI']}
def register(reg):
 reg('eror','python',['-B','/tools/atlas19b/main.py'],[
 ('DEF x = 2\nSET x = x + 5 * 8\nPRINT "Answer " <> x','Answer 42\n'),
 ('PRINT 5 / 0\nPRINT 2\nEROR: DIVIDED BY ZERO\nPRINT 42','42\n'),
 ('DEF a = 0\nPUSH 7\nPUSH 3\nCYCLE 1\nPOP a\nPRINT a','7\n'),
 ('DEF a = 32767\nSET a = a + 1\nPRINT 9\nEROR: OUT OF RANGE\nPRINT a','32767\n'),
 (eror('A "B"\n'),'A "B"\n')
 ],'esolangs.org/w/index.php?title=Eror&oldid=170050')
