import re
def encode(s):
    assert s.endswith('\n')
    pieces = re.split(r'([\x00-\x1f"\\`])',s[:-1])
    return 'PRINT '+' + '.join(str(ord(p))+'[chr]' if i%2 else '"'+p+'"' for i,p in enumerate(pieces))+'\n' 
wrap={'coderscodingcoders':encode}
labels={'coderscodingcoders':['Coders Coding Coders','generational CODE/RUN subset / CPython WASI']}
controls=[
('CODE "SET hi \'Hello, World!\'"\nCODE "PRINT hi"\nRUN\n','Hello, World!\n'),
('SET n 2 + 3 * 4\nPRINT "value " + n\n','value 20\n'),
('COPY a 0,1\nPRINT a\n','COPY a 0,1\nPRINT a\n'),
('SET n 65\nCODE "PRINT " + n + "[chr]"\nRUN\nPRINT "ignored"\n','A\n')]
def register(reg):
    reg('coderscodingcoders','python',['-B','/tools/atlas00c/coders.py'],controls,'esolangs.org/w/index.php?title=Coders_Coding_Coders&oldid=188988')
