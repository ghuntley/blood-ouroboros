def strong(s):
    return "@\n'@'<"+s.translate({ord(ch):f'({ord(ch)})' for ch in '\n\r\t"\\<>#~?*{}()[]&'})+">\n"
wrap={'strong':strong}
labels={'strong':['STRong','Original deterministic STRong subset / Python WASI']}
tests=[("aab\n'aa'c\n'c'dd\n'd'<Q>\n","QQ"),("foo\n^oo^yes\n'f'<bad>\n.yes\n'{f}'bar\n'bar'<#(10)>\n","fbaroo\n"),("x\n:aa:v\n!a!b!v\n!b!<Z>!v\n","ZZ")]
def register(reg):
    reg('strong','python',['-B','/tools/atlas34a/strong.py'],tests,'esolangs.org/w/index.php?title=STRong&oldid=127145')
