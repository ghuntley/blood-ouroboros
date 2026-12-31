from sky58017a import tagprog
labels={'acytag17':['Acyclic Tag','Queue rewriting and table pointers / CPython WASI']}
wrap={'acytag17':tagprog}
controls=[('.65\n.66\n^+^-^','ABA'),('.90\n^.65.66','ABZ'),('+.32^\n.88\n^',' X')]
bad=['.90\n+^','.99\n.']
def register(reg):reg('acytag17','python',['-B','/tools/sky58017c/main.py'],controls,'esolangs.org/w/index.php?title=Acyclic_Tag&oldid=67241')
