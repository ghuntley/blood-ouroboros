def encode(s):
    assert s.endswith('\n') and all(t.strip()==t for t in s[:-1].split('\n'))
    return ''.join('print string '+t+'\n' for t in s[:-1].split('\n'))
wrap={'greenberry':encode}
labels={'greenberry':['GreenBerry','GreenBerry one-line declarations, loops and functions / CPython WASI']}
controls=[('var x = 2\nif @ x > 1: print string ripe berry','ripe berry\n'),
('for 3 times : print leaf','leaf\nleaf\nleaf\n'),
('var nums = [1, 12, 33]\nprint @ nums[1]','12\n'),
('func berries: print eval (2 + 4 - 1)\ncall berries','5\n'),
(encode('A # " B\nX\n'),'A # " B\nX\n')]
bad='print @ missing'
def register(reg):
    reg('greenberry','python',['-B','/tools/spire48620c.py'],controls,'abdur-rahmaanj.github.io/greenberry/syntax.html')
