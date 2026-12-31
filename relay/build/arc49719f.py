def enc(s):
 assert s.isascii() and s.endswith('\n') and '\r' not in s
 return ''.join('PRINT "'+l.replace('"','""')+'"\n' for l in s[:-1].split('\n'))
wrap={'tbas19':enc}
labels={'tbas19':['Tbas','tbas unnumbered block IF, FOR, LET and PRINT / CPython WASI']}
controls=[('FOR i = 1 TO 6\nIF MOD(i,3) = 0 THEN\nPRINT STR$(i);\nEND IF\nNEXT','36'),('LET X$ = "a"\nLET X$ = X$ + "b"\nPRINT X$;"c"','abc\n'),('FOR n = 1 TO 4\nPRINT "x";\nNEXT','xxxx'),(enc('test"\n'),'test"\n')]
reject='FOR i = 1 TO 8\nPRINT i'
def register(reg):reg('tbas19','python',['-B','/tools/arc49719f/main.py'],controls,'rosettacode.org/wiki/FizzBuzz/Basic?oldid=371016#tbas')
