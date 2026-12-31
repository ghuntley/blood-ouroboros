def sapbot08(s):
    assert s.endswith('\n') and '#' not in s
    return ''.join(str(n*10)+' DEBUG;T'+t+'\n' for n,t in enumerate(s[:-1].split('\n'),1))
wrap={'sapbot08':sapbot08}
labels={'sapbot08':['SapbotVM','SVM2 memory, branches and debug evaluator / CPython WASI']}
negative={'sapbot08':('12 BAD;V1','bad instruction')}
def register(reg):
    reg('sapbot08','python',['-B','/tools/arc49708f/main.py'],[
        ('10 ADD;M1;V6;V7\n20 DEBUG;M1','13\n'),
        ('10 ADD;M1;V0;V0\n20 ADD;M1;M1;V1\n30 DEBUG;M1\n40 ALB;M1;V3;V20','1\n2\n3\n'),
        ('10 AQB;V3;V3;V30\n20 DEBUG;Tbad\n30 DEBUG;Tgood','good\n')
    ],'rosettacode.org/wiki/Guess_the_number/With_feedback?oldid=422987#SapbotVM')
