def stacked(s):
    assert '\n' not in s
    return 'push '+s+' a\nmove a c\nout c'
wrap={'stackbased07':stacked}
labels={'stackbased07':['Stack based','ChuckEsoteric08 / independent three-stack interpreter']}
negative={'stackbased07':'pop a'}
def register(reg):
    reg('stackbased07','python',['-B','/tools/spire48607b/main.py'],[
      ('push a a\npush b a\nrev a\nout a\nout a','ab'),
      ('push x c\nrep c x done\njmp c\npop b\nlbl done\npush 42 b\nout b','42'),
      ('inp a\nout a','$'),(stacked('one two'),'one two')
    ],'esolangs.org/w/index.php?title=Stack_based&oldid=164838')
