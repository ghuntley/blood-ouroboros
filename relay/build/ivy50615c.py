def encode(s):
    # 1D marks the two parentheses of (x( literal. 08 reverses, 06 returns.
    assert len(s)>=2 and '\x1d' not in s
    return '\x1d'+s[0]+'\x1d\x1d'+s[1:]+'\x1d\x08\x06\x06'
labels={'dcs15':['Dynamic Contraction System','Stack compiler / CPython WASI']}
wrap={'dcs15':encode}
tests=[('(A((B(~))','AB'),('(x((y(|)','x'),('(1((2())','21'),('\x1done\x1d\x1dtwo\x1d\x06\x06','twoone')]
def register(reg):
    reg('dcs15','python',['-B','/tools/ivy50615c.py'],tests,'esolangs.org/w/index.php?title=Dynamic_Contraction_System&oldid=191803')
