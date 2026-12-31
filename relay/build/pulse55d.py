def amiga(s):
 assert s.endswith('\n') and s.isascii() and '\r' not in s
 return ''.join('PRINT "'+x.translate({34:'"+CHR$(34)+"',59:'"+CHR$(59)+"'})+'"\n' for x in s[:-1].split('\n'))
wrap={'amigabasic':amiga}
labels={'amigabasic':['AmigaBASIC','Original structured AmigaBASIC interpreter / WASI Python']}
def register(reg):
 reg('amigabasic','python',['-B','/tools/pulse55d/run.py'],[
 ('FOR i=65 TO 67\nPRINT CHR$(i);\nNEXT i\n','ABC'),
 ('x=2\nWHILE x<65\nx=x*2\nWEND\nPRINT CHR$(x-63)\n','A\n'),
 ('CALL SayIt\nCALL SayIt\nEND\nSUB SayIt STATIC\nn=n+1\nPRINT CHR$(n+64);\nEND SUB\n','AB'),
 (amiga('hello "you"\nabc\n'),'hello "you"\nabc\n')],'pldb.io/concepts/amigabasic.html')
