def selt(s):
    assert s.endswith('\n') and '\n' not in s[:-1]
    return 'println @data\nreturn\ndata:'+s
wrap={'selt':selt}
labels={'selt':['Selt','Zip self-modifying labels / CPython WASI']}
negative=('goto missing','unknown label')
def register(reg):
 reg('selt','python',['-B','/tools/comet13a/selt.py'],[
 ('x:\nx = 5\nprintln @x*7','35\n'),
 ('goto loop\nn:0\nloop:n = @n+1\nprint @n\ngoto step~(@n<3)\nstep1:goto loop\nstep0:return','123'),
 ('goto start\nf:print hello\nreturn\nstart:call f\nprintln \\ world','hello world\n'),
 ('x = println\\ test\ngoto x\nx:\nreturn','test\n'),
 (selt('a:b "c"\n'),'a:b "c"\n')
 ],'esolangs.org/w/index.php?title=Selt&oldid=166420')
