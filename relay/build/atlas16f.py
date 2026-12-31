import teamrustuzumpl
def umpl_safe(s):
    return teamrustuzumpl.umpl(s).translate({ord(ch):'\\x%02x'%ord(ch) for ch in "'\" $:="})
def typestring(s):
    assert s and not any(ch in s for ch in ' $:=\t\n\r')
    return 'output='+s
wrap={'typestring':typestring,'umpl':umpl_safe}
labels={'typestring':['TypeString','GUAqwq / TypeString pointer interpreter under CPython WASI']}
def register(reg):
    reg('typestring','python',['-B','/tools/atlas16f/typestring.py'],[
        ('$a=b\n$b=foo bar\noutput=$$a','foobar'),
        ('$a=b\n$$a=first\n$b=$b second\noutput=$b','firstsecond'),
        ('name=key\n$key=ok\noutput=$name','ok'),
        (': a a win\n$result=no\nwin\n$result=yes\noutput=$result','yes'),
        ('output=$unset','undefined'),
        (typestring('abc123'),'abc123')], 'esolangs.org/w/index.php?title=TypeString&oldid=191130')
