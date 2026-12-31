def snailtrail(s):
    assert not any(c in s for c in '()\n')
    return '@> lA1 A=1(>,v) P('+s+') (@)'
wrap={'snailtrail':snailtrail}
labels={'snailtrail':['SnailTrail','Ouroboros SnailTrail grid subset / CPython WASI']}
controls=[('@> lA2 +As lA1 A=1s(>,v) P(no) (@)\n> > > > > P(yes) (@)','yes'),('@> lB3 +Bs d1s B=3(>,v) P(hi there) (@)','hi there'),('@> v\n> P(go)\n> > P(!) (@)','go!')]
def register(reg):
    reg('snailtrail','python',['-B','/tools/orbit51b/main.py'],controls,'esolangs.org/wiki/SnailTrail')
