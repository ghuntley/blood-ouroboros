def encode(s):
    esc={i:'\\%03o'%i for i in [*range(32),127]}
    esc.update({34:'\\"',92:'\\\\',10:'\\n'})
    return 'PRINT "'+s.translate(esc)+'";\n'

wrap={'bacon44':encode}
labels={'bacon44':['BaCon','BaCon 5 string expressions and PRINT / Python WASI']}
controls=[
('txt$ = CONCAT$("A", "lpha")\nPRINT UCASE$(LEFT$(txt$, 3))\n','ALP\n'),
('PRINT TALLY("hello", "l")\nPRINT LCASE$("YES");\n','2\nyes'),
('PRINT INSTR("xyzabc", "ab")\nPRINT MID$("abcd",2,2);\n','4\nbc'),
(encode('Hello\n"\\'),'Hello\n"\\')]
def register(reg):
    reg('bacon44','python',['-B','/tools/orbit44a/run.py'],controls,'www.basic-converter.org/documentation.html')
