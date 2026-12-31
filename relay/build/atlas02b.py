def praat(s):
    assert s.isascii()
    escapes={i:'", unicode$ (%d), "'%i for i in [*range(32),39,127]}
    escapes[34]='""'
    return 'appendInfo: "'+s.translate(escapes)+'"\n'
wrap={'praat':praat}
labels={'praat':['Praat Script','Praat numeric and string formulas, for and Info subset / CPython WASI']}
controls=[
    ('s$ = "ab" + "cd"\nappendInfoLine: s$, " ", length (s$) * 3\n','abcd 12\n'),
    ('total = 0\nfor j from 2 to 4\n total = total + j * j\n appendInfo: unicode$ (63 + j)\nendfor\nappendInfoLine: total\n','ABC29\n'),
    (praat('a"b\\c\t\'foo\'\n'),'a"b\\c\t\'foo\'\n')]
def register(reg):
    reg('praat','python',['-B','/tools/atlas02b/praat.py'],controls,'praat.org/manual/Scripting_6_2__Writing_to_the_Info_window.html')
