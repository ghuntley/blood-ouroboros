def keywords(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '”' not in s
    return '1 print “'+s[:-1]+'”\n'
wrap={'keywords':keywords}
labels={'keywords':['Keywords','Keywords numbered lines / CPython WASI']}
def register(reg):
    reg('keywords','python',['-B','/tools/atlas16a/keywords.py'],[
        ('1 end = “hello”\n2 print end\n3 end\n4 print 42','hello\n'),
        ('1 2 = “print 4”\n2 print 0','4\n'),
        ('1 end = 6*7\n2 print end\n3 print 2^3','42\n8\n'),
        (keywords('hi “π!'+'\n'),'hi “π!\n')], 'esolangs.org/w/index.php?title=Keywords&oldid=123288')
