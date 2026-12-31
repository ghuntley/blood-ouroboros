def source(s):
    assert s.endswith('\n') and '\n' not in s[:-1]
    return 'meow "'+s[:-1]+'"'
wrap={'catmeow':source}
labels={'catmeow':['Cat (Language)','Named cats, accumulators, aliases and clean/dirty blocks / Python WASI']}
reject=('meow unknown','unknown cat')
def register(reg):
    reg('catmeow','python',['-B','/tools/pulse11d/main.py'],[
       ('new cat is a\na: eat 21\na: eat eat\na: meow eat','42\n'),
       ('new meow is y\ndirty cat\nclean:\n  y "x"\ndirty:\n  y "d"\neat 5\nthrow up 1\ny eat','d\n4\n'),
       (source('Test\n'),'Test\n')],'esolangs.org/w/index.php?title=Cat_(Language)&oldid=197027')
