def source(s):
    assert s.endswith('\n') and all(x not in s[:-1] for x in (']','>',"'",'\n'))
    return "Jet <1:[PRINT '"+s[:-1]+"'][HALT]>\n"
wrap={'horse':source}
labels={'horse':['Horse','RainbowDash tick and counter interpreter / Python WASI']}
reject=('Jet <0:[HALT]>','invalid skip')
def register(reg):
 reg('horse','python',['-B','/tools/nova11c/main.py'],[
 ('Counter <1:[1I][PRINT][Counter = 3][HALT]>','1\n2\n3\n'),
 ('Sender <1:[Receiver 7I][COLLAPSE]>\nReceiver <2:[PRINT][HALT]>','7\n'),
 ('Red <1:[Blue 5I]>\nGreen <1:[Blue 4I]>\nBlue <1:[PRINT]> <[PRINT "collision"][HALT]>','collision\n'),
 (source('Hello\n'),'Hello\n')],'esolangs.org/w/index.php?title=Horse&oldid=156906')
