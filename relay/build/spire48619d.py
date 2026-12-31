def encode(s):
    assert '"' not in s and s.isascii()
    return '"'+s+'".\n'
wrap={'cosol19':encode}
labels={'cosol19':['COSOL','Multiple stacks, comparisons and counted loop subset / CPython WASI']}
controls=[('#2##3#*;["a".]','aaaaaa'),('"a""b"#0#|~..','ab'),('"2">;[#3#;["a".]"b".]','aaabaaab'),(encode("Hi\nthere\n"),"Hi\nthere\n")]
reject='#2#;["a".'
def register(reg):reg('cosol19','python',['-B','/tools/spire48619d/cos.py'],controls,'esolangs.org/wiki/COSOL')
