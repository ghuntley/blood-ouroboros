import json
def emit(s):
 assert s.endswith('\n') and s.isascii() and '\n' not in s[:-1]
 return 'PRINT '+json.dumps(s[:-1])+'\n' 
wrap={'twfun':emit}
labels={'twfun':['TWFUNSETDCMFIU','Interpreter A base control flow and variables subset / QuickJS']}
def register(reg):
 reg('twfun','qjs',['--std','--script','/tools/spire48648e.js'],controls,'esolangs.org/wiki/TWFUNSETDCMFIU')
controls=[('SET a TO "one"\nIF a = "two" THEN PRINT "T"; ELSE PRINT "F";\n', 'F\n'), ('SET v TO "hi"\nPRINT v\n', 'hi\n'), ('START LOOP\nPRINT "stop"\nEXIT\nEND LOOP\n', 'stop\n'), ('SET v TO "abc"\nSET y TO v\nPRINT y\n', 'abc\n')]
negative='PRINT never\n'
