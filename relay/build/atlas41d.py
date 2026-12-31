HEADER='start_up = proc()\npo: stream := stream$primary_output()\n'
END='end start_up\n'
def encode(s):
    assert s.isascii()
    buf=[HEADER]
    import re
    for token in re.findall(r'[ -!#-\[\]-~]+|[\x00-\x1f"\\\x7f]',s):
        if token[0]=='"' or token[0]=='\\' or not token[0].isprintable():
            buf.append('stream$putc(po, char$i2c('+str(ord(token))+'))\n')
        else:buf.append('stream$puts(po, "'+token+'")\n')
    return ''.join(buf)+END
labels={'clu':['CLU','Local CLU start_up procedures with stream and integer iterator operations / CPython WASI']}
wrap={'clu':encode}
controls=[
(HEADER+'total: int := 0\nfor i: int in int$from_to(1, 5) do\ntotal := total + i * i\nend\nstream$putl(po, "sum=" || int$unparse(total))\n'+END,'sum=55\n'),
(HEADER+'for n: int in int$from_to_by(67,65,-1) do\nstream$putc(po, char$i2c(n))\nend\n'+END,'CBA'),
(HEADER+'s: string := "a"\ns := s || s\nstream$puts(po, s || "!")\n'+END,'aa!'),
(encode('a%"\\\n'),'a%"\\\n')]
def register(reg):
    reg('clu','python',['-B','/tools/atlas41d/run.py'],controls,'en.wikipedia.org/wiki/CLU_(programming_language)')
