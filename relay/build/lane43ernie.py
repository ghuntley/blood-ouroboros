labels={'ernie':['Ernie','Independent subset / CPython WASI']}
ref='github.com/f-prime/Ernie/tree/0b63fef06efc15e8e6806c61a85f8fe37435817b'
tests=[
 ('set n = 6\nmath n = n * 7\nif n == 42 pass\nfunc pass\n say "ok"\nendfunc\n','ok\n'),
 ('set n = 3\nwhile n > 0 tick\nfunc tick\n say "x"\n math n = n - 1\nendfunc\n','x\nx\nx\n'),
 ('set msg = "abc"\nsay msg\n','abc\n')]
def register(reg):
    reg('ernie','python',['-B','/tools/lane43ernie/main.py'],tests,ref)
def emit(s):
    assert s.isascii() and s.endswith('\n') and not any(t in s for t in ['"','  ','$n','$r','$t','\r','\t'])
    return 'say "'+s[:-1].replace('\n','$n')+'"\n'
wrap={'ernie':emit}
