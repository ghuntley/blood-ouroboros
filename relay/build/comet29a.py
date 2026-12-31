def encode(s):
    assert '\0' not in s
    return "$'"+s.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')+"'\n0%(0-0)\n"
labels={'mezzo':['Mezzo','Local Stegoratops integer expression interpreter / CPython WASI']}
wrap={'mezzo':encode}
tests=[("5+6\n#0*2\n0/3\n0/(0-0)","22"),("#0+2\n1/(10-0)","246810"),("$0x4241\n#abs -010 + sign -9\n0%3\n0%(0-0)",'AB7'),(encode("a\\b'c\n"),"a\\b'c\n")]
def register(reg):
    reg('mezzo','python',['-B','/tools/comet29a/main.py'],tests,'esolangs.org/w/index.php?title=Mezzo&oldid=174187')
