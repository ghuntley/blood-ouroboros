labels={'delimit':['Del|m|t','Independent subset / CPython WASI']}
ref='github.com/MistahFiggins/Delimit/tree/1a5424882e5bdb2bc5a6d0821c36b2d0dfd2325e'
def code(ops):
    return '~'.join(chr(64+c) if type(c)==int else c for c in ops)
def num(n,digits=0):
    ds=str(n).zfill(digits)
    a=[int(ds[0])]
    for c in ds[1:]:
        a.extend([9,1,10,12,int(c),10])
    return a
def emit(s):
    assert s and s.isascii() and '~' not in s and '\x00' not in s
    # Keep the last valid index on the stack, probing source with GET.
    a=[0]
    for k in reversed(range(24)):
        w=num(1<<k)
        a.extend([15]+w+[10,20,18,18]+w+[12,10])
    # A fixed-width decimal expression avoids a dependency on its own length.
    # Load fragments right-to-left. Compute quotes to keep predecessors quote-free.
    prefix=[]
    for i,fragment in enumerate(reversed(s.split(chr(34)))):
        if i:
            prefix.extend(num(34))
        if fragment:
            prefix.extend((26,fragment))
    def program(offset):
        return code(prefix+a+num(offset,5)+[11,30,25,"U\n"])
    offset=len(program(0))-len(s)-1
    assert offset<100000 and len(s)+offset<2**24
    return program(offset)
wrap={'delimit':emit}
tests=[('F~G~L~X~_','42 '),('Z~cba~C~^~Y~_','cba'),('A~]~G~H~X~_','8 '),('@Z~ab~Y~_','a'),('B~T~Y~_','T')]
def register(reg):
    reg('delimit','python',['-B','/tools/lane43delimit/main.py','~'],tests,ref)
