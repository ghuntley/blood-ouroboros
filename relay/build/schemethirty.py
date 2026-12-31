def forwhile(s):
 assert s.isascii() and '\0' not in s
 return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r')+'"(,#)'
wrap={'forwhile':forwhile}
labels={'forwhile':['ForWhile','Scheme loop interpreter']}
def register(reg):
 reg('forwhile','qjs',['--std','--script','/tools/schemethirty/forwhile.js'],[
 ('3(48+#)','321'),
 ('65 66 67 3,#.##','ACC'),
 ('1[6 11*#]0[65#]','B'),
 ('"foo"(.# .1)','oof'),
 (forwhile('hi"there\n'),'hi"there\n')],
 'github.com/bsoelch/ForWhile')
