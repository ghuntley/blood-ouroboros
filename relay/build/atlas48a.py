def main(body):
    return 'import io\nprocedure main()\n'+body+'\nend\n'
def encode(s):
    assert s.isascii()
    escape=str.maketrans({'\n':'\\n','\r':'\\r','\t':'\\t','"':'\\"','\\':'\\\\'})
    return main('dest := FileStream.stdout\n'+'\n'.join('dest.writes("'+s[i:i+8192].translate(escape)+'")' for i in range(0,len(s),8192)))
wrap={'objecticon':encode}
labels={'objecticon':['ObjectIcon','Object Icon io and string subset / CPython WASI']}
def register(reg):
    reg('objecticon','python',['-B','/tools/atlas48a/objecticon.py'],[
        (main('outstream := FileStream.stdout\nx := reverse("abc")\noutstream.write(repl(x,2))'),'cbacba\n'),
        (main('FileStream.stdout.writes(uchar(65) || reverse(u"xy"))'),'Ayx'),
        (main('x := ord("z")\nFileStream.stdout.write(x)'),'122\n')],
        'objecticon.sourceforge.net/IoPackage.html')
