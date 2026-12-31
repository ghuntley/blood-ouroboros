def encode(s):
    assert s.isascii() and not any(c in s for c in '\x00\x01\x02')
    # Queue 2 holds bytes. Dispatch to the queue at each byte's value.
    # Each handler regenerates itself before jumping to the next one.
    # Empty data returns zero, selecting the immutable empty queue.
    payload=s.translate({**{i:'\\x%02x'%i for i in range(33)},92:'\\\\',127:'\\x7f'})
    return '=a1+a1=bA=ib\n'+payload+'\n'+('iiI\\x0d=ob=bA=ibiiI\\x0d\n'*125)
wrap={'bauberqueue':encode}
labels={'bauberqueue':['Bauberqueue','Local self-modifying integer queue machine / Rust WASI']}
controls=[
    ('+a1+a1=oA=oA=oA=oA=oA=oA=oA=oA=oA=oA=oA=oA=oA=oA\nHello, World!\\n','Hello, World!\n'),
    ('+i1'+'\\x06'*13+'\n+a1+a1+a1=b1iiB=oAiiB\nHello, World!\\n','Hello, World!\n'),
    ('=aIA+a1=oa-a1=oa','BA'),
    ('=b1+b1=bB=oB\n\\x03\nz','z'),
    ('=a1+a1aa1=oA=oA=oA\nxy','yxx'),
    (encode('AaAAB"\\\n! '),'AaAAB"\\\n! ')]
def register(reg):
    reg('bauberqueue','atlas04d',[],controls,'esolangs.org/wiki/Bauberqueue')
