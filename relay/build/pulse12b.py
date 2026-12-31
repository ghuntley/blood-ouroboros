def esketit(s):
    assert s.endswith('\n')
    return 'CB on the beat\n'+''.join("Smashin' on your bitch, esketit\nOuu, m%d\nYeah, yeah, %s, brr\nYeah, ouu, wow\n"%(i,line) for i,line in enumerate(s[:-1].split('\n')))
wrap={'esketit':esketit}
labels={'esketit':['Esketit','Esketit variable declarations / CPython WASI']}
def register(reg):
 init='CB on the beat\n'
 var='Only wear designer, esketit\nOuu, %s\nYeah, yeah, %s, brr\nYeah, ouu, wow\n'
 show="Smashin' on your bitch, "
 reg('esketit','python',['-B','/tools/pulse12b/main.py'],[
 (init+var%('foo','Hello')+show+'foo','Hello\n'),
 (init+var%('f','blue')+var%('g','red')+show+'g\n'+show+'f','red\nblue\n'),
 (esketit('Hello World\n')+show+'m0','Hello World\nHello World\n')
 ],'esolangs.org/w/index.php?oldid=116044')
