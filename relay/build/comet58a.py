def encode(s):
    assert s.endswith('\n')
    delim='~qx~'
    while delim in s:delim+='~'
    return 'say '+delim+' '+s[:-1]+delim+'\n'
wrap={'fexl':encode}
labels={'fexl':['Fexl','Fexl lambda calculus, lazy bindings and say / CPython WASI']}
controls=[
 ('say ((\\x * x x) 7)','49\n'),
 ('\\twice=(\\f \\x f (f x)) say (twice (+ 3) 4)','10\n'),
 ('say (eq 1 2 "no" "yes") say ((\\x "lazy") (say "not evaluated"))','yes\nlazy\n'),
 (encode('a\\b\n~qx~"quoted"\n'),'a\\b\n~qx~"quoted"\n')]
def register(reg):
    reg('fexl','python',['-B','/tools/comet58a/fexl.py'],controls,'www.fexl.com/intro')
