def emit(s):
    return '"'+s.replace('"','"\'"\',"')+'"\n'
wrap={'laiyes':emit}
labels={'laiyes':['Laiyes','Independent working-value interpreter / CPython WASI']}
tests=[
('+6x+1y~x*y,','42'),("+1y+5x{~y*xy~x-1x}_y",'720'),
("'1'+'1',",'2'),("'abc'`2&'!'x_x",'b!'),('+3>4"no":|"yes":','yes'),
(emit('a "b"\nhello\\1\n'),'a "b"\nhello\\1\n')]
def register(reg):
    reg('laiyes','python',['-B','/tools/comet15a/laiyes.py'],tests,'esolangs.org/w/index.php?title=Laiyes&oldid=109002')
