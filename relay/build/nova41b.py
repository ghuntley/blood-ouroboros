from nova41a import console
wrap={}
labels={}
def register(reg):
    reg('iwbasic','python',['-B','/tools/nova41b/main.py'],[
        (console('DEF t:STRING\nt="apple"\nPRINT UCASE$(LEFT$(t,3)),'),'APP'),
        (console('DEF n:INT\nn=64+2\nPRINT CHR$(n)\nPRINT LEN("test"),'),'B\n4'),
        (console('PRINT RIGHT$("abcd",2)+LEFT$("xy",1),'),'cdx')],
        'rosettacode.org/wiki/Category:IWBASIC')
