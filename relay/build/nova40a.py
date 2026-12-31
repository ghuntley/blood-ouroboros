import re
def mumps(s):
    assert s.isascii()
    parts=re.split(r'([\0-\x1f\x7f]+)',s)
    return 'MAIN WRITE '+','.join(('$CHAR('+','.join(str(ord(c)) for c in x)+')') if i%2 else '"'+x.replace('"','""')+'"' for i,x in enumerate(parts) if x)+'\n QUIT\n'
def robot(s):
    assert s.isascii() and not re.search(r'[\0-\x08\x0b\x0c\x0e-\x1f\x7f]',s)
    return 'task main(){writeDebugStream("'+s.translate({37:'%%',34:'\\"',92:'\\\\',10:'\\n',13:'\\r',9:'\\t'})+'");}\n'
wrap={'ansmumps':mumps,'robotc':robot}
labels={'ansmumps':['ANS MUMPS','Local MUMPS scalar command subset / CPython WASI'],'robotc':['robotc','Local ROBOTC task and debug stream subset / CPython WASI']}
tests={
'ansmumps':[('RUN SET A=2+3*4\n WRITE A,!,2+(3*4),!\n QUIT\n','20\n14\n'),
 ('START SET W="Hello"\n WRITE $EXTRACT(W,2,4)_"!",$LENGTH(W),!\n','ell!5\n'),
 (' W $C($A("Z")-1),!\n','Y\n'),
 (mumps('He said "Hi".\n'),'He said "Hi".\n')],
'robotc':[('task main(){int k=3; k=k*5+1; writeDebugStreamLine("k=%d",k);}','k=16\n'),
 ('task main(){int a=65; writeDebugStream("%c",a+1); writeDebugStreamLine("!");}','B!\n'),
 ('task main(){int i=1; while(i<4){writeDebugStream("%d",i);i++;}}','123'),
 (robot('100% "abc"\\\n'),'100% "abc"\\\n')]}
refs={'ansmumps':'mumps-dev.github.io/jsr/Demo/','robotc':'www.robotc.net/WebHelpArduino/scr/general_programming/Debug%20Stream/Debug_Stream.htm'}
negative={'ansmumps':'TEST WRITE $BAD(3)\n','robotc':'task main(){writeDebugStream("%d");}'}
def register(reg):
    for key in labels:reg(key,'python',['-B','/tools/nova40a/'+key+'.py'],tests[key],refs[key])
