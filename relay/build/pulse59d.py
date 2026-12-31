import json
def turtlescript(s):
    assert s.isascii() and s.endswith('\n')
    return 'make `msg '+json.dumps(s[:-1])+'\nprint :msg\n'
wrap={'turtlescript':turtlescript}
labels={'turtlescript':['TurtleScript','Console expressions, named bindings, lists and loops / CPython WASI']}
tests=[
 ('make `x 0 repeat 6 [ x = :x + 7 ] print x','42\n'),
 ('ifelse 2 < 1 [ print 0 ] [ print reverse "drawer" ]','reward\n'),
 ('for [i 5 1 -2] [ print i ]','5\n3\n1\n'),
 ('nums = [4 6 8] print first nums print last nums print count nums','4\n8\n3\n'),
 ('x = 2 while x > 0 [ print x x = x - 1 ]','2\n1\n'),
 (turtlescript('A"\\\nB\n'),'A"\\\nB\n')]
def register(reg):
    reg('turtlescript','python',['-B','/tools/pulse59d/turtle.py'],tests,'esolangs.org/w/index.php?title=TurtleScript&oldid=191500')
