def pakhi(s):
    assert '"' not in s and s.endswith('\n')
    return 'দেখাও "'+s[:-1]+'";\n'
wrap={'pakhi':pakhi}
labels={'pakhi':['Pakhi','Pakhi Bengali statement subset / Python WASI']}
controls=[('নাম মান = ৬ * ৭; দেখাও মান;','৪২\n'),('নাম তালিকা = [৩, ৪]; যদি তালিকা[০] < ৪ { দেখাও "হ্যাঁ"; } অথবা { দেখাও "না"; }','হ্যাঁ\n'),('নাম ক = ০; লুপ { যদি ক > ২ { থামাও; } _দেখাও ক; ক = ক + ১; } আবার;','০১২'),(pakhi('a\\b\nc\n'),'a\\b\nc\n')]
def register(reg):
    reg('pakhi','python',['-B','/tools/atlas58b/pakhi.py'],controls,'github.com/Shafin098/pakhi-bhasha/tree/9805017f595169a9b49c9f36d9b30bbbee3e7b28')
