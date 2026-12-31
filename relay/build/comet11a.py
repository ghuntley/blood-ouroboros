import re
def source(s):
    assert s.isascii() and s.endswith('\n')
    parts=[('34' if part=='"' else '"'+part+'"') for part in re.split('(")',s[:-1]) if part]
    return 'prints('+ ' .. '.join(parts or ['""']) +');\n'
wrap={'luminol':source}
labels={'luminol':['Luminol','Zaikawo byte-value language / Python WASI']}
reject=('prints(undeclared);','undefined value')
def register(reg):
 reg('luminol','python',['-B','/tools/comet11a/main.py'],[
   ('a : "A"; printn(a + 1); prints(a + 1);','66\nB\n'),
   ('prints(-"abc"); prints("a" .. 98 .. "c");','cba\nabc\n'),
   ('x : 3; & x {printn(x);x : x - 1;} ? x {prints("no");} % {prints("ok");}','3\n2\n1\nok\n'),
   (source('A"B\n'),'A"B\n')],'codeberg.org/zaikawo/luminol/src/commit/461b0d2f46f5f9562b42e97d83368b037fd20a7d')
