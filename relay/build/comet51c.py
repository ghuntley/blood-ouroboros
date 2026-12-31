def potatoscript(s):
    assert s.endswith('\n') and not set('/_').intersection(s.replace('__INSERT_TABLE__',''))
    return '~-'+s[:-1]+'_~'
wrap={'potatoscript':potatoscript}
labels={'potatoscript':['Potatoscript','Single-character numeric and text interpreter / Python WASI']}
samples=[('~+%6>%7^~','42\n'),('~+%3!%3-ignored_~',''),('~-hi_%/++^%~','hi\n2'),(potatoscript('x\ny\n'),'x\ny\n')]
bad=['-no~','~-no~','~+&%0~']
def register(reg):
    reg('potatoscript','python',['-B','/tools/comet51c/potatoscript.py'],samples,'github.com/nanobot567/potscr/blob/107fe61e49f86c09047471b290994ef3b81ba70f/potscr.py')
