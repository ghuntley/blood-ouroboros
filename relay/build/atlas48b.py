def encode(s):
    assert s.isascii()
    escape=str.maketrans({'\n':'\\n','\r':'\\r','\t':'\\t','"':'\\"','\\':'\\\\'})
    parts=['var fragment = ""']
    for i in range(0,len(s),8192):
        chunk=s[i:i+8192].translate(escape).replace('${','$" + "{').replace('<%','<" + "%')
        parts.extend(['fragment = "'+chunk+'"','System.out.print(fragment)'])
    return '\n'.join(parts)+'\n'
wrap={'gosu':encode}
labels={'gosu':['Gosu','Gosu script and Java String subset / CPython WASI']}
def register(reg):
    reg('gosu','python',['-B','/tools/atlas48b/gosu.py'],[
        ('var x = " ABc ".trim()\nprint(x.toLowerCase() + x.length())','abc3\n'),
        ('var i = 3 + 2\nvar name = "Jane"\nprint("Hi ${name} #${i}")','Hi Jane #5\n'),
        ('var x = "abcde"\nx = x.substring(1,4)\nSystem.out.print(x.toUpperCase())','BCD')],
        'github.com/gosu-lang/gosu-lang')
