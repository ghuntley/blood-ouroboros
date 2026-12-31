import re
def ahead(s):
    if any(ord(c)>65535 for c in s):
        raise ValueError('Ahead text output supports BMP only')
    def emit(m):
        z=m[0]
        if z[0] in '\0\r\n"':
            return str(ord(z))+'o'
        return '"'+z[::-1]+'"W'
    return re.sub('[^\0\r\n"]+|[\0\r\n"]',emit,s)+'@\n'
wrap={'ahead':ahead}
labels={'ahead':['Ahead','Original Rust interpreter, Ahead subset']}
def register(reg):
    reg('ahead','worldahead',[],[('6 7*v\n@O  <','42'),('j@O42#','0424'),('12&3t+O@','15'),(ahead('Hi"#\nπ\n'),'Hi"#\nπ\n')],'github.com/ajc2/ahead/tree/4ea28ee2b7ae3ab8c3cd2f622abfadfd14021534')
