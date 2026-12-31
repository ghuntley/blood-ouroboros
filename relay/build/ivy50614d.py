import re
def emit(s):
 return ''.join('push $'+str(ord(t))+'\n' if t in ' "\n\t\r;' else 'dump "'+t+'"\n' for t in re.split('([" ;\n\r\t])',s) if t)+'inv\nLoop:\npop EAX\nout 0 EAX\nempty EAX\ncmp EAX $0\nje Loop\nend\n'
controls=[('mov EBX $6\nmul EBX $11\nout 0 EBX\nend','B'),('jmp Main\nInc:\nadd EAX $1\nret\nMain:\nmov EAX $64\ncall Inc\nout 0 EAX\nend','A'),(emit('hello world!'),'hello world!')]
negative='pop EAX\nend'
labels={'poochie14':['Poochiewuddledumpling-Boobledarling','Independent subset interpreter / CPython WASI']}
wrap={'poochie14':emit}
def register(reg):reg('poochie14','python',['-B','/tools/ivy50614d/main.py'],controls,'esolangs.org/w/index.php?title=Poochiewuddledumpling-Boobledarling&oldid=75791')
