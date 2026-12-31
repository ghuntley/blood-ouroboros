def source(s):
    return ' Put 34 Meow '.join('Purr "'+t+'"' if t else '' for t in s.split('"')).strip()+' Exit\n'
wrap={'meowmart':source}
labels={'meowmart':['Meow (Martsadas)','Martsadas two-register machine / Python WASI']}
reject=('Go -1 missing','unknown label')
def register(reg):
 reg('meowmart','python',['-B','/tools/nova11a/main.py'],[
 ('Put 65 Cat again Meow Put a+1 Go a-68 again Exit','ABC'),
 ('Put 67 Move Put b-2 Meow Move Meow Exit','AC'),
 ('Get Go a done Purr "bad" Cat done Purr "EOF" Exit','EOF'),
 (source('A"bc"\n'),'A"bc"\n')],'esolangs.org/w/index.php?title=Meow_(Martsadas)&oldid=149797')
