import re
def encode(s):
    assert s.isascii()
    body=' + '.join('"'+t.replace('"','""')+'"' if 32<=ord(t[0])<127 else 'chr('+str(ord(t))+')' for t in re.findall(r'[ -~]+|[\s\S]',s))
    return 'namespace Message\nfunction text() as string\nreturn '+body+'\nend function\nend namespace\nsub main()\nprint Message.text();\nend sub\n'
wrap={'brighterscript':encode}
labels={'brighterscript':['BrighterScript','BrighterScript namespaces and typed function subset / CPython WASI']}
controls=[
('namespace Calc\nfunction square(x as integer) as integer\nreturn x*x\nend function\nend namespace\nsub main()\nprint chr(Calc.square(8)+1)\nend sub','A\n'),
('namespace Demo\nfunction greet(w as string) as string\nreturn "hi " + w\nend function\nend namespace\nsub main()\nx = Demo.greet("Ada")\nprint UCase(x);\nend sub','HI ADA'),
('sub main()\nprint lcase("HELLO")\nend sub','hello\n'),
(encode('Hi "test"\n\\\tOK'),'Hi "test"\n\\\tOK')]
bad=['sub main()\nprint Missing.foo()\nend sub','namespace Bad\nfunction square(n as integer) as integer\nreturn n*n\nend function\nend namespace\nsub main()\nprint Bad.square("text")\nend sub']
def register(reg):
    reg('brighterscript','python',['-B','/tools/pulse17a/brs.py'],controls,'github.com/rokucommunity/brighterscript')
