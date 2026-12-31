def boxedlang(s):
 assert s.endswith('\n') and s.isascii() and not set('~|$\t\r\n').intersection(s[:-1]) and '//' not in s
 return 'say '+s[:-1].replace(' ','~')+'|0\n'
wrap={'boxedlang':boxedlang}
labels={'boxedlang':['BoxedLANG','BoxedLANG console and marks subset / CPython WASI']}
tests=[('box name|world\nsay hello~$name|0\ndel name\n','hello world\n'),('box a|6\nmath n|$a|*|7\nsay $n\n','42\n'),('box n|3\nmark repeat\nsay $n|0\nmath n|$n|-|1\njumpif $n|!=|0|repeat|m\n','3\n2\n1\n'),('test ok|x|x|==|yes|no\nsay $ok\n','yes\n')]
def register(reg):
 reg('boxedlang','python',['-B','/tools/atlas09f/boxes.py'],tests,'esolangs.org/wiki/BoxedLANG')
