"""Fly's line-oriented memory and label interpreter."""
def encode(s):
 assert s.isascii() and s.endswith('\n') and '\r' not in s
 lines=s[:-1].split('\n')
 assert all(t==t.strip() and 'store' not in t for t in lines)
 return ''.join('store '+t+'\n' for t in reversed(lines))+''.join('say remember %d\n'%i for i in reversed(range(len(lines))))
wrap={'aslconsole':encode}
labels={'aslconsole':['A Simple Language With A Console','Local Fly memory and label language / Python WASI']}
controls=[
 ('store orange\nlabel fruit\nstore radish\nlabel root\nsay recall root\nsay recall fruit\n','radish\norange\n'),
 ('store one\nstore two\nsay remember last\nforget\nsay remember last\n','two\none\n'),
 ('store discarded\nlabel old\nforget all\nstore fresh\nlabel new\nsay remember 0\nsay recall new\n','fresh\nfresh\n'),
 ('tell Name\nAlice\nlabel visitor\nsay recall visitor\n','Alice\n'),
 (encode('ab"c\n\nNext\n'),'ab"c\n\nNext\n')]
def register(reg):reg('aslconsole','python',['-B','/tools/orbit39a/memory.py'],controls,'esolangs.org/w/index.php?title=A_Simple_Language_With_A_Console&oldid=111129')
bad=['say remember 0','say recall no','unsupported 7']
