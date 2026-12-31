def snakel(s):
    assert s.endswith('\n') and '\r' not in s
    return 'def main:\n    tell["'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace("'", "\\x27")+'"]\n'
wrap={'snakel':snakel}
labels={'snakel':['Snakel','Original typed statement and case interpreter / CPython WASI']}
negative={'snakel':('num a="eso"','Wrong value type')}
def register(reg):
    reg('snakel','python',['-B','/tools/comet08c/main.py'],[
       ('num i=2\nif i=0(tell[0]) | i=1(end) | tell[3]','3\n'),
       ('def main:\n    num x=6\n    num y=7\n    tell[x*y]\n    ignore\n    tell[2]','42\n'),
       ('num i=1\nif i=0(tell[0]) | i=1(end) | tell[3]\ntell[4]',''),
       (snakel('say "yes"\n\\left\n'),'say "yes"\n\\left\n'),
    ],'esolangs.org/w/index.php?title=Snakel&oldid=204280')
