def brainasm(s):
    assert s.endswith('\n') and '\t' not in s
    return ': 1\np+\n: 3\np+\n'+''.join("; '"+line+"\nfc\n" for line in s[:-1].split('\n'))
wrap={'brainasm':brainasm}
labels={'brainasm':['BrainASM','mishyakovskiy BrainASM / Lua WASI']}
def register(reg):
 reg('brainasm','lua',['/tools/pulse12a/main.lua'],[
 (": 1\np+\n: 3\np+\n; 'Hello World!\nfc\n",'Hello World!\n'),
 (': 1\np+\n: 3\np+\n: 6\n* 7\nib 41\nfc\nei\n','42\n'),
 (': 4\np+\n: 63\n+ 2\nfc\n','A\n')
 ],'github.com/mishyakovskiy/brainasm/tree/c4637c9e0a7794399452249099202b40f590a33f')
