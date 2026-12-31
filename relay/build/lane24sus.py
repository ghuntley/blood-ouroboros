# SPDX-License-Identifier: 0BSD
def amogusscript(s):
    assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
    return 'gus 2, sugoma, if gus is 1: "'+s[:-1]+'"\n'
wrap={'amogusscript':amogusscript}
labels={'amogusscript':['AmogusScript','Quito0567 / independent Python core']}
def register(reg):
    reg('amogusscript','python',['-B','/tools/lane24sus.py'],[
        ('gus 38, 4 (mogus), gus','42\n'),
        ('gus1 2, 3 {gus1, sugoma}, if gus1 is 7: 8, if impostor: 9','2\n1\n0\n9\n'),
        ('gus 5, 7 (mogus, if gus is 7: eject), gus','7\n'),
        ('height of "comma, braces {}"','16\n'),
        (amogusscript("hello, (a) {b} [[c]]\\x41\n"),"hello, (a) {b} [[c]]\\x41\n")
    ],'esolangs.org/w/index.php?title=AmogusScript&oldid=163932')
