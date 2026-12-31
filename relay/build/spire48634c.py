def encode(s):
    assert '"' not in s and '#' not in s
    return '"'+s+'";\n'
wrap={'reactioncan':encode}
labels={'reactioncan':['ReactionCan','ReactionCan macro expansion, accumulator and can simulation / CPython WASI']}
controls=[('Twice;"$";"$";!;Twice.Red;"";','RedRed\n'),('Go;"+$";!;+5;-8;1.*a;2b;Go.test;','+test'),(encode('X;Y\n'),'X;Y\n')]
negative='Loop;Loop.$;!;Loop.x;'
def register(reg):reg('reactioncan','python',['-B','/tools/spire48634c/run.py'],controls,'esolangs.org/w/index.php?title=ReactionCan&oldid=36315')
