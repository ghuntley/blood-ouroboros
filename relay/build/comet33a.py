"""Lines rewrites a command into Cat do end, which emits Extended Foo."""
def lines(s):
    t=s.replace('\\','\\\\').replace('/','\\/')
    prefix=''
    for marker,text in [('~c!','CatDo:'),('~x!','"$c124"'),('~y!','\\'*16),('~z!','\\'*4)]:
        if marker not in t and text in t:
            prefix+='/'+marker+'/'+text.replace(chr(92),chr(92)*2)+'/'
            t=t.replace(text,marker)
    return prefix+t
def catdoend(s):
    assert '|' not in s and '\n' not in s and '\r' not in s
    return 'CatDo: ferry\nmeow|'+s+'|\n:End\n'
esc={i:'"$c'+str(i)+'"' for i in [*range(32),34,124,127]}
def extendedfoo(s):
    assert s.isascii()
    return '&1(1"'+s.translate(esc)+'"'
wrap={'lines':lines,'catdoend':catdoend,'extendedfoo':extendedfoo}
labels={'lines':['Lines','Local string rewrite and character input interpreter / CPython WASI'],
'catdoend':['Cat do end','Local cat memory, conditionals, sleep and output subset / CPython WASI'],
'extendedfoo':['Extended Foo','Local conditional tape and stack machine subset / CPython WASI']}
refs={'lines':'Lines&oldid=45213','catdoend':'Cat_do_end&oldid=183063','extendedfoo':'Extended_Foo&oldid=40181'}
tests={'lines':[
('/ab/c/abab','cc'),('/ab//aabbX','X'),(r'\/b\/','/b/'),(r'/x/y//y/z/xx','zz')],
'catdoend':[
('CatDo: fur\ncat = 42\n:End\nCatDo: fur\nif cat == 42\nmeow|Y|\n:End','Y'),
('CatDo: A\nc.B = 12\n:End\nCatDo: B\nif cat =! 12\nmeow|N|\nmeow|Y|\nsleep\nmeow|N|\n:End','Y')],
'extendedfoo':[('&6@*7[41$i>&$i','426'),('&4{$i-1)0}','4321'),('&2(3"bad"]1$i',''),('&65535+2$i(1$c65','1A')]}
def register(reg):
    for k in labels:
        reg(k,'python',['-B','/tools/comet33a/'+k+'.py'],tests[k],'esolangs.org/w/index.php?title='+refs[k])

tests['catdoend'].append(('CatDo: fur\ncat = 17\n:End\nCatDo: fur\nif cat == 17\nmeow|seventeen|\n:End','seventeen'))
