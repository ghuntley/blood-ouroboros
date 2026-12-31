def emit(s):
    assert s.endswith('\n') and '\r' not in s
    return ''.join('output '+line+'\n' for line in s[:-1].split('\n'))
wrap={'deathscript':emit}
labels={'deathscript':['DeathScript','Independent three-register interpreter / CPython WASI']}
tests=[
('set B 6\nset C 7\nmath mul\noutvar A\n','42\n'),
('set B 10\nset C 3\nmath mod\nswitch B\nmath sub\noutvar A\noutvar B\n','-2\n1\n'),
('set A name\nset C next\nswitch C\noutvar A\noutvar C\n','next\nname\n'),
('set B -14\nset C 3\nmath div\noutvar A\nmath mod\noutvar A\n','-4\n-2\n'),
(emit('Hello, World!\nsecond line\n'),'Hello, World!\nsecond line\n')]
def register(reg):
    reg('deathscript','python',['-B','/tools/orbit22a/death.py'],tests,'esolangs.org/w/index.php?title=DeathScript&oldid=73023')
