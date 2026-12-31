import json
def div13(s):
    a=0
    r=[]
    text=''
    for c in s:
        if c not in '"[]\n':
            text+=c;continue
        if text:r.append('"'+text+'"');text=''
        if abs(ord(c)-a)>10:
            if a:r.append('/-')
            target=ord(c)
            p=int(target**.5)
            r.append('+'*p+'*')
            a=p*p
        r.append('+'*(ord(c)-a)+'-'*(a-ord(c))+'O')
        a=ord(c)
    if text:r.append('"'+text+'"')
    return ''.join(r)+('/-' if a else '')+'#'
def wr13(s):
    assert not set('[]').intersection(s)
    return '>['+s+'] <.'
def try13(s):
    assert '\n' not in s
    return 'Message is an esolang about '+s+'\n== Main ==\n Output is Message\n'
def sub13(s):
    assert s.startswith('Message is an esolang about >[') and s.endswith('\n')
    return 'print({ sageMes :: (sage)(Mes) => #2#1 }'+s[7:-1]+')\n'
def pb13(s):
    assert s.endswith('\n')
    return ''.join(str(i*10)+' PRINT "'+t.replace('"','""')+'"\n' for i,t in enumerate(s[:-1].split('\n'),1))
def blast13(s):return '.begin\ncursor 1,1\ndisplay '+json.dumps(s)+'\nreturn\n'
wrap={f.__name__:f for f in (blast13,pb13,sub13,try13,wr13,div13)}
wrname='Wrredlaldeddandthid ishellplease help me yhi issumbeare anlr uuu ayanno nko noo jon i vant cnsbt cnatvic angncinzisgnnciI sbajufbx this is chaod eji hths i haoc this vjaosoid'
labels={n:[label,'Independent '+description+' / CPython WASI'] for n,label,description in [
('blast13','Blast','communications script terminal renderer'),
('pb13','ProgressBASIC','numbered lines and conditional arithmetic'),
('sub13','Subtext','rlauff flat regex scopes and capture substitution'),
('try13','Try','variable and Main sentence interpreter'),
('wr13',wrname,'local deque and subprogram registers'),
('div13','DIVCON','reversible accumulator subset with immediate output')]}
negative={'blast13':('cursor 0,1','invalid cursor'),'pb13':('10 INVALID','unknown statement'),'sub13':('print({ x :: y => z })','no arm matched'),'try13':('Who knows','unknown sentence'),'wr13':('[]','direction expected'),'div13':('++?','unknown operation')}
def register(reg):
    def add(n,tests,ref):
        reg(n,'python',['-B','/tools/ivy50613a/'+n+'.py'],tests,ref)
    wiki='esolangs.org/w/index.php?title='
    add('blast13',[('.begin\ndisplay "ABC"\ncursor 1,2\ndisplay "D"\nreturn','ADC'),('display "Hi"\nclear\ndisplay "X"','X'),('cursor 2,3\ndisplay "Hi"\nreturn\nclear','\n  Hi')],'rosettacode.org/wiki/Terminal_control/Cursor_positioning?oldid=420338#Blast')
    add('pb13',[('10 PRINT 6*7','42\n'),('20 PRINT A+3\n10 LET A=5','8\n'),('10 IF 1>2 THEN PRINT 3\n20 PRINT 1+2*3','7\n')],'rosettacode.org/wiki/Arithmetic/Integer?oldid=419820#ProgressBASIC')
    add('sub13',[('print({ world, hello :: (.*), (.*) => #2, #1! })','hello, world!\n'),('print({ foo :: bar => no || ^f => yes })','yes\n'),('print({ ABC :: (.)(.)(.) => #3#2#1 })','CBA\n')],wiki+'Subtext&oldid=205353')
    add('try13',[('A is a Hi\nThe output is A','Hi'),('X is a hello\nB is a X\nX is a bye\nOutput is B','hello'),('A is an esolang about sky\n== Main ==\n Output is A','sky')],wiki+'Try&oldid=200473')
    add('wr13',[('>[A] >[B] <. >.','AB'),('>[A] >[B] >. >.','BA'),('>[foo] >{1} >1 <1 >. <.','foofoo')],wiki+wrname.replace(' ','_')+'&oldid=202235')
    add('div13',[('++*o','4\n'),('++o++','2\n5\n'),('++++++++*+O/-#','A')],wiki+'DIVCON&oldid=79365')
