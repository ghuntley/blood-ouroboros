def dyalect(s):
    assert s.endswith('\n')
    return 'print(<['+s[:-1].replace(']>',']>]>')+']>)\n'
wrap={'dyalect':dyalect}
labels={'dyalect':['Dyalect','Dyalect strings and console subset / CPython WASI']}
cases=[
('let x = 6\nlet y = 7\nprint("result = \\(x*y)")\n','result = 42\n'),
('let s = "abcdef"\nprint(s[1..3],s[-2..], separator:":")\n','bc:ef\n'),
('var t = " bunny "\nt = t.Trim().Upper()\nprint(t.Reverse(),t.Length())\n','YNNUB,5\n'),
('print("abc".Replace("b","d"), terminator:"!")\n','adc!'),
(dyalect('a\\b\n"note" ]>\n'),'a\\b\n"note" ]>\n')]
def register(reg):
    reg('dyalect','python',['-B','/tools/orbit07a/dyalect.py'],cases,'github.com/vorov2/dyalect/wiki/String')
