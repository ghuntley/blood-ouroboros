def wikisix(s):
    assert '/' not in s and '\\n' not in s
    return 'esolangs.org/w/wiki/w.php?title='+s+'/Talk:[[w]]'
def safe(s):
    assert s.endswith('\n')
    b=s[:-1].replace('”','”p”‘“').replace('/','”p01\\-‘“').replace('\\n','”p]1\\-‘“n')
    return 'S"“'+b+'”O'
wrap={'wikisix':wikisix,'wcda':safe}
labels={'wikisix':['Wiki/wiki/wiki/wiki/wiki/wiki/','Wiki variable, arithmetic and template interpreter / CPython WASI']}
def register(reg):
    reg('wikisix','python',['-B','/tools/comet09b/wiki.py'],[
      (wikisix('Hello, world!'),'Hello, world!'),
      ('esolangs.org/a/wiki/a.php?title=6/esolangs.org/b/wiki/b.php?title=7/esolangs.org/c/Esolang:a&b&c&action=multiply/Talk:[[c]]','42'),
      ('esolangs.org/a/wiki/a.php?title=xy/Template:show/Talk:[[a]]/File:end.png/Category:show/Category:show','xyxy'),
      ('Special:Quine','Special:Quine')],'esolangs.org/w/index.php?title=Wiki/wiki/wiki/wiki/wiki/wiki/&oldid=178304')
