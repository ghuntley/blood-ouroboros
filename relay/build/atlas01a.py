def emit(s):
    assert s.isascii() and '\x00' not in s
    quoted=s.translate({i:'\\x%02x'%i for i in [*range(32),34,92,127]})
    return '.data\nbytes:\n.string "'+quoted+'"\n.text\nmain:\nmov A, bytes\nagain:\nload B, A\njeq done, B, 0\nputc B\nadd A, 1\njmp again\ndone:\nexit\n'
wrap={'elvmir':emit}
labels={'elvmir':['ELVM-IR','ELVM eli / WASI SDK 35']}
def register(reg):
    reg('elvmir','atlas01a',[],[('main:\nmov A, 68\nagain:\nsub A, 1\nputc A\njgt again, A, 65\nexit\n','CBA'),('.data\nnum:\n.long 66\n.text\nmain:\nload C, num\nadd C, 1\nputc C\nexit\n','C'),(emit('Hello "there"\\\n'),'Hello "there"\\\n')],'github.com/shinh/elvm/tree/16709484df76b5f104a0fc7ae503aee4c9796907/ir')
