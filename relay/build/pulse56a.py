def encode(s):
    return 'r'+s.replace('y','yy').replace('r','yr').replace('\n','yn')+'ro\n'
wrap={'ix':encode}
labels={'ix':['Ix','string and expression-cycle interpreter / CPython WASI']}
quine='rpgqyryrgcorpgqrrgco'
controls=[('rHello, Woyrld!ynro','Hello, World!\n'),('rabcrtho','b'),
          ('rkeyyrrvalyruerpgo','valrue'),
          ('rAbrrCDrco','AbCD'),(quine,quine)]
def register(reg):
    reg('ix','python',['-B','/tools/pulse56a/ix.py'],controls,'esolangs.org/w/index.php?title=Ix&oldid=117669')
