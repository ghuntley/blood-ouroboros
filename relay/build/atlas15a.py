def ditch(s):
    return '"'+s.replace('?','??').replace('"','?"')+'" .\n'
wrap={'ditch':ditch}
labels={'ditch':['Ditch','Ditch stack and level interpreter / CPython WASI']}
def register(reg):
    reg('ditch','python',['-B','/tools/atlas15a/main.py'],[
        ('"ab" : < + .','abb'),
        ('"a" "b" = if "wrong" else "right" then .','right'),
        ('"xy" : : : : : "< ." @','y'),
        ('"abc" begin < : "c" = until .','c'),
        (ditch('a?"x\n'), 'a?"x\n')
    ],'esolangs.org/w/index.php?title=Ditch&oldid=106066')
