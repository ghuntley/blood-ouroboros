from pulse08a import frame
def varaq(s):
    assert '"' not in s and '\n' not in s
    return frame(s,'"'+s+'" disp')
wrap={'varaq':varaq}
labels={'varaq':["Var'aq",'Original Klingon and English stack interpreter / CPython WASI']}
negative={'varaq':('boq','stack underflow')}
def register(reg):
    reg('varaq','python',['-B','/tools/pulse08d/main.py'],[
       ('0 ~ A cher 1 ~ B cher 6 { A B boq latlh cha\' B "A" cher "B" cher } vangqa\'','1235813'),
       ('~ add3 { boq boq cha\' } pong 1 2 3 add3','6'),
       ('6 7 mul 42 eq? { "yes" disp } ifyes','yes'),
       ('"hello" "!" tlheghrar cha\'','hello!'),
       (varaq('1.2.3.'),'1.2.3.')
    ],'esolangs.org/w/index.php?title=Var%27aq&oldid=126395')
