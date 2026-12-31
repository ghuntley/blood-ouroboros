def quest(s):
    assert s.endswith('\n') and '/' not in s and '\\' not in s
    return ''.join(line+'/\n' for line in s[:-1].split('\n'))
wrap={'quest':quest}
labels={'quest':['Quest','ChuckEsoteric08 line transitions / CPython WASI']}
def register(reg):
 reg('quest','python',['-B','/tools/spire48612c/main.py'],[
 ('Hello, World!/','Hello, World!\n'),
 ('A/3\nB/\nC/4\nD/9','A\nC\nD\n'),
 ('One/3\nTwo/99\nThree/2','One\nThree\nTwo\n')
 ],'esolangs.org/w/index.php?oldid=96634')
