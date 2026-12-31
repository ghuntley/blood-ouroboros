def encode(s):
    assert s.endswith('\n') and "'" not in s
    return ''.join("echo '"+line+"'\n" for line in s[:-1].split('\n'))
wrap={'hamcsh':encode}
labels={'hamcsh':['Hamilton C shell','Hamilton C shell local variables and control-flow subset / CPython WASI']}
controls=[('set name = orbit\necho $name','orbit\n'),
('foreach i (red blue)\n echo pre$i\nend','prered\npreblue\n'),
('foreach i (A B)\n foreach j (x y)\n echo $i$j\n end\nend','Ax\nAy\nBx\nBy\n'),
('set a = red\nif ($a == red) echo yes\nif ($a != red) echo no','yes\n'),
(encode('a"$x\\\nY\n'),'a"$x\\\nY\n')]
bad='foreach i (x y)\necho $i'
def register(reg):
    reg('hamcsh','python',['-B','/tools/pulse20a.py'],controls,'hamiltonlabs.com/UserGuide/Utilities/whereis.htm')
