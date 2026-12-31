def program(body):
    return 'TIME FOR CLASS\nA Enters the school\nA IS 0 YEARS OLD\n'+body+'\nCLASS IS DISMISSED'
def encode(s):
    assert '\n' not in s and '\r' not in s
    return program('OK CLASS, '+s)
wrap={'teacher':encode}
labels={'teacher':['Teacher','Independent Teacher classroom subset / CPython WASI']}
negative='TIME FOR CLASS\nOK CLASS, forbidden\nCLASS IS DISMISSED'
def register(reg):
    reg('teacher','python',['-B','/tools/nova10c/main.py'],[
        (encode('Hello, World!'),'Hello, World!'),
        (program('A IS 6 YEARS OLD\nOK A WHATS A TIMES 7\nA SAY YOUR NAME OR YOUR WILL BE EXPELLED'),'42'),
        (program('A IS 64 YEARS OLD\nB Enters the school\nB IS 65 YEARS OLD\n*AFTER LUNCH*\n*ONE PRESENTATION LATER*'),'AB'),
        (program('A YOU PASSED\nA IF YOUR GRADE IS EXACTLY 1 PERCENT THEN\nOK CLASS, Yes\nOR ELSE\nOK CLASS, No\nNOW SHOW ME YOUR GRADE'),'Yes')
    ],'esolangs.org/w/index.php?title=Teacher&oldid=195882')
