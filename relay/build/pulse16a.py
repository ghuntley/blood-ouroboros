import re
def encode(t):
    assert t.isascii() and '\r' not in t
    return ''.join('output '+{'"':'Q','\n':'N'}.get(x,'"'+x+'"')+'\n' for x in re.findall('[^"\n]+|["\n]',t))+'terminate'
wrap={'wheat':encode}
labels={'wheat':['Wheat','Independent cyclic IO and register interpreter / CPython WASI']}
controls=[('input a\nif a "x":\n output a\n terminate\noutput "x"','xx'),
 ('input a\nif a "a":\n for-input b:\n  if b "c":\n   output "!"\n  output b\n terminate\noutput "abc"','abcb!c'),
 ('input 2\nif not 2 Q:\n output Q\nif 2 Q:\n output N\n terminate','"\n'),(encode('foo\n"bar"'),'foo\n"bar"')]
negative='if not x "y":\n  output x\nterminate'
def register(reg):reg('wheat','python',['-B','/tools/pulse16a/wheat.py'],controls,'esolangs.org/wiki/Wheat')
