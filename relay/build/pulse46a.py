def natural(s):
 assert s.endswith('\n') and '\r' not in s
 return ''.join("WRITE NOTITLE '"+v.replace("'","''")+"'\n" for v in s[:-1].split('\n'))+'END\n'
wrap={'natural':natural}
labels={'natural':['NATURAL','Original Natural structured report subset / CPython WASI']}
def prog(s):
 return 'DEFINE DATA LOCAL\n1 #N (I4)\n1 #I (I4)\nEND-DEFINE\n'+s+'\nEND\n'
controls=[(prog('MOVE 6 TO #N\nMULTIPLY #N BY 7\nWRITE NOTITLE #N'),'42\n'),(prog('FOR #I = 1 TO 4\nADD #I TO #N\nEND-FOR\nWRITE NOTITLE #N'),'10\n'),(prog('MOVE 9 TO #N\nSUBTRACT 2 FROM #N\nWRITE NOTITLE #N'),'7\n'),(natural("a'b\nnext\n"),"a'b\nnext\n")]
negative=prog('MOVE 1 TO #UNDECLARED')
def register(reg):
 reg('natural','python',['-B','/tools/pulse46a.py'],controls,'rosettacode.org/wiki/Category:NATURAL')
