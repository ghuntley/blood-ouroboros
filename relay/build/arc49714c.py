def emit(s):
 assert s.isascii() and '\0' not in s
 return '#'+ '#22'.join('"'+x+'"' for x in reversed(s.split('"')))+'":z;,#6v\n'[1:]
controls=[('#7#9*#2+,;','A'),('#FF#42+,;','A'),('"ab"s,,;','ba'),(emit('Hello!'),'Hello!')]
negative='"unterminated'
labels={'backwords14':['Backwords','Independent subset interpreter / CPython WASI']}
wrap={'backwords14':emit}
def register(reg):reg('backwords14','python',['-B','/tools/arc49714c/main.py'],controls,'esolangs.org/w/index.php?title=Backwords&oldid=82599')
