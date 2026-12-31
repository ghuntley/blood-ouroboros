def source(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '❯' not in s
    return '❮'+s[:-1]+'❯\n₫\n'
wrap={'fileexists':source}
labels={'fileexists':['0x80070050','Three-string rewriting machine / Python WASI']}
reject=('❮x❯\n↢1↣\n↢2↣\n','duplicate a')
def register(reg):
    reg('fileexists','python',['-B','/tools/pulse11b/main.py'],[
       ('❮xyzzyx❯\n↢A↣\n⋢B⋣\n⟨xyz⟩\n¤\n◎\n','xyzzyxAB'),
       ('❮xyxyx❯\n↢x↣\n⋢y⋣\n⟪0∧1⟫\n₫\n◎\n','xyxyx\n01010\n'),
       (source('test\n'),'test\n')],'esolangs.org/w/index.php?title=0x80070050&oldid=203047')
