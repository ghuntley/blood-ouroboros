def eremias2(s):
    assert s.isascii() and s.endswith('\n')
    text=s[:-1].replace('\\','\\\\').replace('"','\\x22').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')
    return '10 msg = "'+text+'"\n20 print msg\n'
wrap={'eremias2':eremias2}
labels={'eremias2':['Eremias 2','Single-core hexadecimal lines, conditions and lists / CPython WASI']}
tests=[
 ('0f n = 3\n10 n > 0 ? print n; n--; goto #10 : goto 0\n','3\n2\n1\n'),
 ('10 seq = [6,7]\n11 seq = append seq, 5\n12 print (len seq)\n13 print (seq\'0*seq\'1)\n','3\n42\n'),
 ('01 goto "again"\n02 print "skip"\n03.again print (n+6^2)\n','36\n'),
 (eremias2('x;"\\abc\n{?}:$\n'),'x;"\\abc\n{?}:$\n')]
def register(reg):
    reg('eremias2','python',['-B','/tools/comet59d/er2.py'],tests,'esolangs.org/w/index.php?title=Eremias_2&oldid=129907')
