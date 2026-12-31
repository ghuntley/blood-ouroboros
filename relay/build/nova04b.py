import re
def program(body,decls=''):
    return 'ENTRY { title } {} {}\n'+decls+'FUNCTION {emit} {\n'+body+'\n}\nREAD\nEXECUTE {emit}\n'
def bibtexstyle(s):
    if not s.endswith('\n'):raise ValueError('expected complete lines')
    code=[]
    for x in re.split(r'([\[\]"/\\\n])',s):
        if not x:continue
        if x=='\n':code.append('newline$')
        elif x=='"':code.append('quote$ write$')
        elif x in '[]/\\':code.append('#%d int.to.chr$ write$'%ord(x))
        else:code.append('"'+x+'" write$')
    return program(' '.join(code)).replace('\n',' ').rstrip()
wrap={'bibtexstyle':bibtexstyle}
labels={'bibtexstyle':['BibTeX Style','Independent .bst postfix evaluator, empty bibliography / CPython WASI']}
controls=[
 (program('#6 #7 + int.to.str$ write$ newline$'),'13\n'),
 (program('"abc" duplicate$ * write$ newline$'),'abcabc\n'),
 (program('#3 \'n := { n #0 > } { n int.to.str$ write$ n #1 - \'n := } while$ newline$', 'INTEGERS { n }\n'),'321\n'),
 (program('"ab" "ab" = \'yes \'skip$ if$ newline$', 'FUNCTION {yes} { "YES" write$ }\n'),'YES\n'),
 (bibtexstyle('a[]"\\/\n\nx\n'),'a[]"\\/\n\nx\n')]
def register(reg):
    reg('bibtexstyle','python',['-B','/tools/nova04b/main.py'],controls,'mirrors.ctan.org/biblio/bibtex/base/btxhak.pdf')
