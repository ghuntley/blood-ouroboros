def encode(s):
    assert s.isascii()
    text=[]
    for line in s.splitlines(keepends=True):
        start=0
        while start<len(line) and line[start].isspace():
            text.append('pet MEW '+str(ord(line[start])));start+=1
        end=len(line.rstrip())
        if start<end:
            text.append('@print = '+line[start:end])
            start=end
        text.extend('pet MEW '+str(ord(c)) for c in line[start:])
    return '\n'.join(text+['yif',''])
wrap={'furasm':encode}
labels={'furasm':['FurASM','FurASM register machine / CPython WASI']}
controls=[
 ('pet OWO 7\nlik OWO 6\npet DMW OWO\nyif','42'),
 ('pet OWO 3\npet DMW OWO\nbop OWO 1\npat OWO\nwig 2\nyif','321'),
 ('pnc 4\npet MEW 33\nyif\npet MEW 65\nnuz','A!'),
 ('pet uwu 42\nwag uwu 3 3\npat uwu\npet MEW 88\npet DMW uwu','0'),
 ('wig 4\n@print = ABC\nyif','C'),
 (encode('  One;two=3\n\t\nA  B\n'),'  One;two=3\n\t\nA  B\n')]
def register(reg):
    reg('furasm','python',['-B','/tools/atlas24d/furasm.py'],controls,'github.com/Martmists-GH/furasm/tree/9d3dd56a37b5c85aa5e810aeeecb325da0e0b4b0')
