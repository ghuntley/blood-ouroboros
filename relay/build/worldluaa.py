def emit(s):
    return ' chr 34 '.join('set a "'+v+'" out a' for v in s.split('"'))+'\n'
wrap={'ccasm':emit}
labels={'ccasm':['CCasm','NihilisticPuffin/CCasm']}
def register(reg):
    reg('ccasm','lua',['/tools/worldluaa/asm.lua'],[('psh 6 psh 7 mul ldr b out b','42'),('set a 65 cpy a b chr b','A'),(emit('A "b"\\c\n'),'A "b"\\c\n')],'github.com/NihilisticPuffin/CCasm')
