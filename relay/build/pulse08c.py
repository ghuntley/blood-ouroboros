from pulse08a import frame
def synt08(s):
    assert "'" not in s and '\n' not in s
    return frame(s,"define source as '"+s+"'\nprint source without newlines\n")
wrap={'synt08':synt08}
labels={'synt08':['◀◀SYNTHESIZE▶▶','Original string fusion and control interpreter / CPython WASI']}
negative={'synt08':('print unset','undefined name')}
def register(reg):
    reg('synt08','python',['-B','/tools/pulse08c/main.py'],[
       ('define x as "Hello"\nsynthesize x + " world!" into message\nprint message','Hello world!\n'),
       ('define x as "3"\nwhile x greater than "0" do\n print x without newlines\n synthesize x + -1 into next\n evaluate arithmetic-wise next into x','321'),
       ('define a as "0"\nnegate next\nif a equals "0" then\n print "no"\nelse\n print "yes"','yes\n'),
       (synt08('"abc" disp'),'"abc" disp')
    ],'esolangs.org/w/index.php?title=%E2%97%80%E2%97%80SYNTHESIZE%E2%96%B6%E2%96%B6&oldid=198583')
