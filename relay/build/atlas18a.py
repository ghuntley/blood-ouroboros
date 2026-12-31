import json
def source(s):
    return 'print '+json.dumps(s,ensure_ascii=False)+';\n'
wrap={'assert18':source}
labels={'assert18':['Assert','Assert statements / Python WASI']}
def register(reg):
    reg('assert18','python',['-B','/tools/atlas18a/main.py'],[
        ('x=7*6;assert x==42;print x;assert missing;print 99;', '42'),
        ('x=1:2:3:4;@sum=@sum+x;assert x==1;print @sum;', '10'),
        ('assert 1; print -5/2; print ":"; print 3<<2;', '-3:12'),
        (source('a;"\\b\ntest'), 'a;"\\b\ntest')], 'esolangs.org/w/index.php?title=Assert&oldid=195739')
