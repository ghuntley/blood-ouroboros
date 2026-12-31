def edgelisp(source):
    assert source.endswith('\n')
    return '(print "' + source[:-1].replace('\\','\\\\').replace('"','\\"') + '")\n'

wrap={'edgelisp':edgelisp}
labels={'edgelisp':['EdgeLisp','manuel/edgelisp / QuickJS']}
def register(reg):
    reg('edgelisp','qjs',['--std','--script','/tools/worldlispb-edgelisp.js'],[
        ('(print (* 6 7))','42\n'),
        ('(print (if #t "yes" "no"))','yes\n'),
        ('(print (let ((x 5)) (+ x x)))','10\n')
    ],'github.com/manuel/edgelisp/tree/59cb1e4345677c22dd51202f61621380c862c1c8')
