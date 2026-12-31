import json

def hotcocoa(source):
    assert source.endswith('\n')
    return '(console.log '+json.dumps(source[:-1],ensure_ascii=False)+')\n'

wrap={'hotcocoa':hotcocoa}
labels={'hotcocoa':['Hot Cocoa Lisp','hot-cocoa-lisp 0.1.11 / QuickJS']}
def register(reg):
    reg('hotcocoa','qjs',['--std','--script','/tools/worldlispa-hotcocoa.js'],[
        ('(console.log (* 6 7))','42\n'),
        ('(console.log (if (= 5 4) "no" "yes"))','yes\n'),
        ('(console.log (square 9))','81\n')
    ],'registry.npmjs.org/hot-cocoa-lisp/0.1.11')
