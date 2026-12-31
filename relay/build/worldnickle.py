def nickle(s):
    assert s and s.isascii() and '\x00' not in s
    tail=s[1:].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
    return 'rational n = '+str(ord(s[0]))+'/257; printf("%c%s", numerator(n), "'+tail+'");\n'
wrap={'nickle':nickle}
labels={'nickle':['Nickle','Nickle rational arithmetic subset / CPython WASI']}
tests=[
 ('printf("%d", 6*7);\n','42'),
 ('rational a = 10/6; printf("%d/%d",numerator(a),denominator(a));\n','5/3'),
 ('rational t = 0.1 + 0.2; printf("%d", numerator(t*10));\n','3'),
 ('printf("%d", -7 // 3);\n','-3'),
 (nickle('p"\\%\nABC\n'),'p"\\%\nABC\n')]
def register(reg):
    reg('nickle','python',['-B','/tools/worldnickle/nickle.py'],tests,'nickle.org/manual.html')
