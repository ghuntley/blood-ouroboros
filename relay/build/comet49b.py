def encode(s):
    assert s.endswith('\n') and s.isascii()
    out=['macro main']
    for line in s[:-1].split('\n'):
        if '#' in line or '[]' in line or '{}' in line or '\r' in line:
            out.extend('cout '+str(ord(c)) for c in line)
            out.append('pr')
        else:out.append('pr '+line.replace(' ','[]').replace('\t','{}'))
    return '\n'.join(out+['halt',''])
wrap={'macrobeep':encode}
labels={'macrobeep':['MacroBeep','PixelatedStarfish / original macro and tape interpreter on Python WASI']}
controls=[
('macro main\n add 3\n label again\n out\n sub\n solar again\n pr','321\n'),
('macro bump\n add 2\n rt\nmacro main\n add 63\n do bump\n cout\n halt','A'),
('macro main\n sub\n str\n right\n sub 5\n stat 2\n right\n out\n pos','2502'),
('macro main\n add 2\n jovian 2\n pr no\n pr Hello[]World','Hello World\n'),
(encode('Hi []{}!\n\t##\n'),'Hi []{}!\n\t##\n')]
negative='macro main\ndo missing'
def register(reg):
    reg('macrobeep','python',['-B','/tools/comet49b.py'],controls,'esolangs.org/w/index.php?title=MacroBeep&oldid=93977')
