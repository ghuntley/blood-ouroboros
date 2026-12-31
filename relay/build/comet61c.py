def entry(code):
    return '/world/New()\n'+''.join('    '+s+'\n' for s in code.split('\n'))
def encode(s):
    assert s.isascii() and s.endswith('\n')
    def line(t):
        marker='/'
        while marker in t:marker+=':'
        text=t.replace('\\',marker).replace('"','\\"').replace('[','\\[')
        return 'world.log << replacetext("'+text+'", "'+marker+'", ascii2text(92))'
    return entry('\n'.join(line(t) for t in s[:-1].split('\n')))
wrap={'dm':encode}
labels={'dm':['DM','Dream Maker world startup, ranges and logging / CPython WASI']}
controls=[
 (entry('var/a = 6\nvar/b = 7\nworld.log << "value [a*b]"'),'value 42\n'),
 (entry('var/total = 0\nfor(var/i in 1 to 4)\n    total += i\nworld.log << "[total]"'),'10\n'),
 (entry('for(var/i in 65 to 67)\n    world.log << ascii2text(i)'),'A\nB\nC\n'),
 (encode('a "q" [abc] \\foo\n\nlast\n'),'a "q" [abc] \\foo\n\nlast\n')]
def register(reg):reg('dm','python',['-B','/tools/comet61c.py'],controls,'www.byond.com/docs/guide/chap08.html')
