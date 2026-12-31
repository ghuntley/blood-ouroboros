def encode(s):
    assert '$' not in s and '\n' not in s and '\r' not in s and '[halt]' not in s
    return '$'+s+'[halt]\n'
wrap={'dollarreplacement':encode}
labels={'dollarreplacement':['$replacement','Ordered substitution and boundary rules / CPython WASI']}
controls=[('(once)$apple\napple$pear[halt]','pear'),('(once)$11\n(string)11$true[halt]\n(string)01$false[halt]','true'),('(once)$abcabc\n(start)ab$X\n(end)bc$Y[halt]','XcaY'),('(once)$xxx\nx$o','ooo'),(encode('xyz'),'xyz')]
bad=['missing delimiter','a$b$c']
def register(reg):
    reg('dollarreplacement','python',['-B','/tools/spire48617b/rewrite.py'],controls,'esolangs.org/w/index.php?title=$replacement&oldid=190929')
