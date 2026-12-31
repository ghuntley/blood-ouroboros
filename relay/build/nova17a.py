import re
def encode(s):
    assert s.isascii()
    return ''.join(str(ord(t))+"'" if t[0]=='"' or ord(t[0])<32 or t[0]=='\x7f' else '"'+t+'"i' for t in re.findall(r'[^"\x00-\x1f\x7f]+|[\s\S]',s))+'0q\n'
wrap={'bogusforth':encode}
labels={'bogusforth':['BogusForth','BogusForth quotation and variable subset / CPython WASI']}
controls=[
("50b!b:8-i0q","42"),
("def down b:i b:1-b!\n3b![b:][down]#10'0q","321\n"),
('0["yes"i]["no"i]?1["!"i]?0q','no!'),
('65\'0q"hidden"i','A'),
(encode('Test "here"\nXY\\n'),'Test "here"\nXY\\n')]
bad=['[0][1i#','i','1-','"missing']
def register(reg):
    reg('bogusforth','python',['-B','/tools/nova17a/bogus.py'],controls,'esolangs.org/w/index.php?title=BogusForth&oldid=30808')
