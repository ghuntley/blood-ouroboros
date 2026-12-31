def source(s):
    assert s.endswith('\n') and '\n' not in s[:-1]
    assert all(x not in s for x in (' plus ',' minus ',' times ',' divided by '))
    assert s[:-1] not in ('print','input','relay')
    return 'relay='+s[:-1]+'\nrelay=print\n'
wrap={'thiseqthat':source}
labels={'thiseqthat':['This=That','This=That reactive formula and loop subset / CPython WASI']}
controls=[
 ('x=7\ny=x times 6\ny=print\nx=5\ny=print\n','42\n30\n'),
 ('x=3\nwhile loop n=x>0\nx=print\nx=x minus 1\nwhile loop n=end\n','3\n2\n1\n'),
 ('a=wind\nb=mill\nc=a plus b\na=water\nc=print\n','watermill\n'),
 (source('Hello, world!\n'),'Hello, world!\n')]
def register(reg):
    reg('thiseqthat','python',['-B','/tools/orbit02b/thiseqthat.py'],controls,'esolangs.org/w/index.php?title=This%3DThat&oldid=160961')
