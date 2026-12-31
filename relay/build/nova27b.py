def quirklang(s):
    assert s.endswith('\n') and '"' not in s and '\r' not in s
    return '@start\n@loop 1\n'+''.join('  @print "'+line+'"\n' for line in s[:-1].split('\n'))+'@end\n'
wrap={'quirklang':quirklang}
labels={'quirklang':['QuirkLang','Independent command interpreter / CPython WASI']}
tests=[('@start\n@print 5 @add 7\n@end\n','12\n'),('@start\n@loop 3\n  @print 12 @subtract 5\n@end\n','7\n7\n7\n'),('@start\n@loop 2\n  @print "A"\n  @loop 2\n    @print 1\n@end\n','A\n1\n1\nA\n1\n1\n')]
invalid=['@start\n@loop 2\n@end','@start\n@print 2 @subtract\n@end','@print "X"']
def register(reg):
 reg('quirklang','python',['-B','/tools/nova27b/quirklang.py'],tests,'esolangs.org/w/index.php?title=QuirkLang&oldid=194526')
