def encode(s):
    assert s.isascii()
    return chr(34)+s.translate({i:chr(34)+str(i)+chr(39)+chr(34) for i in [*range(32),34,127]})+chr(34)+chr(10)
wrap={'fake':encode}
labels={'fake':['FAKE','FAKE data space, return stack and subroutines / CPython WASI']}
controls=[
 ('[6*]2:7 2;!.','42 '),
 ('4[$][$ .1-]#%','4 3 2 1 '),
 ('5 7<["yes"]["no"]?65\'','yesA'),
 ('1 2 3@...','1 3 2 '),
 (encode('X"Y\n'),'X"Y\n')]
def register(reg):
    reg('fake','python',['-B','/tools/comet58b/fake.py'],controls,'esolangs.org/w/index.php?title=FAKE&oldid=127036')
