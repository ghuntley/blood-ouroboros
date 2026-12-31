"""RiLOLCODE text, with the documented backslash escapes."""
def prog(body):return 'START WITH 1.0\n'+body+'\nEND\n'
def encode(s):
 assert s.isascii()
 t=s.translate({34:'\\Q',92:'\\\\',10:'\\n',9:'\\t',13:'\\x[000d]'})
 return prog('PRINT "'+t+'" INLINELY')
wrap={'rilolcode':encode}
labels={'rilolcode':['RiLOLCODE','RiLOLCODE structured statements and expressions / Python WASI']}
controls=[
 (prog('DEFINE a AND INITIALIZE IT TO 6\nSET a TO a MULTIPLY BY 7\nPRINT (FORCIBLY CHANGE THE VALUE OF a TO STRING)'),'42\n'),
 (prog('DEFINE n AND SET ITS TYPE TO INTEGER\nLOOP THE CODES FOR 3 TIMES:\nINCREASES n\nPRINT (FORCIBLY CHANGE THE VALUE OF n TO STRING) INLINELY\nENDLOOP.'),'123'),
 (prog('IF 2 IS LESS THAN 1 IS TRUE:\nPRINT "no"\nOTHERWISE:\nPRINT "yes"\nENDIF'),'yes\n'),
 (prog('DEFINE n AND INITIALIZE IT TO 3\nLOOP THE CODES UNTIL n IS EQUAL TO 0 IS TRUE:\nPRINT "x" INLINELY\nSET n TO n MINUS 1\nENDLOOP.'),'xxx'),
 (prog('DEFINE a AND INITIALIZE IT TO "left"\nPRINT LINK a AND " right" TOGETHER'),'left right\n'),
 (encode('ab\n"t"\\\t'),'ab\n"t"\\\t')]
bad=[prog('SET absent TO 3'),prog('PRINT "open'),prog('IF TRUE IS TRUE:\nPRINT "x"'),prog('UNKNOWN 0')]
def register(reg):reg('rilolcode','python',['-B','/tools/comet32c/ri.py'],controls,'esolangs.org/w/index.php?title=RiLOLCODE&oldid=143447')
