import re
def eacal(s):
    code=['init chars']
    for c in ';\r':
        if c in s:
            code.extend(['push chars number '+str(ord(c)), 'set c'+str(ord(c))+' exec chars -- func tochar'])
    for part in re.split('([;\r\n])',s):
        if part:
            code.append('put newline' if part=='\n' else 'put get c'+str(ord(part)) if part in (';','\r') else 'put string '+part)
    return '\n'.join(code)+'\n'

labels={'eacal':['eacal','Independent eacal subset']}
wrap={'eacal':eacal}
def register(reg):
    reg('eacal','python',['-B','/tools/p4eacal/run.py'],[
        ('init n\npush n number 6\npush n number 7\nprint exec n -- func mul','42\n'),
        ('set x string ok\nif number 0\nprint string bad\nprint get x','ok\n'),
        ('goto there\nput number 1\nlabel there\nput number 2','2'),
        (eacal('a;\\\"\'\nx\r\n'),'a;\\\"\'\nx\r\n')],
        'github.com/ConorOBrien-Foxx/eacal/tree/ee7ab6c2fcd8c6d259c823e9e0b2a9b6bfa700b5')
