def cfl(s):
    assert '\\n' not in s
    return '1 $'+s.replace(',',',,').replace('\n',',\n')+'\n2 print\n'
labels={'comefrom2':['ComeFrom2','Numbered come-from control flow and deferred operations / Python WASI']}
wrap={'comefrom2':cfl}
controls=[
('10 #6,20 *,30 #7,40 println','42\n'),
('1 #3,2 comefromif 7,3 dup,4 print,5 -,6 #1,7 nop,8 println','3210\n'),
('10 $go,20 comefrom 15,30 println,11 +,12 $od,16 $no','good\n'),
('1 $A,2 $B,3 #2,4 reach,5 print,6 println','AB\n'),
(cfl('Hi, there!\n\nπ\\042\n'),'Hi, there!\n\nπ\\042\n')]
def register(reg):
    reg('comefrom2','python',['-B','/tools/orbit56b/run.py'],controls,'esolangs.org/w/index.php?title=ComeFrom2&oldid=75231')
