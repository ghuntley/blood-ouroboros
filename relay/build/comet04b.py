from json import dumps
def program(expr,defs=''):
    return 'import "stdlib/base.hpl"\n'+defs+'def main() = '+expr+'\n'
def hapyli(s):
    assert '\0' not in s
    return program('(print-string '+dumps(s,ensure_ascii=False)+')')
labels={'hapyli':['HaPyLi','Independent HaPyLi functions, conditionals and heap subset / CPython WASI']}
wrap={'hapyli':hapyli}
controls=[
(program('(print-number (fact 5))','def fact (x) = (if (== x 0) 1 (* x (fact (-- x))))\n'),'120'),
(program('(do (print-char (+ 0x40 1)) (print-number (- 10 3)))'),'A7'),
(program('let x = "xyz" in (do (print-char (ref x 1)) (print-string (++ x)))'),'yyz'),
(hapyli('A"B\\C\n'),'A"B\\C\n')]
def register(reg):
    reg('hapyli','python',['-B','/tools/comet04b/main.py'],controls,'github.com/wspace/cybis-hapyli/tree/b64934583553d0e00f511727c1e3f8e38d7a7fa1')
