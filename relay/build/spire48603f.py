def encode(s):
    assert chr(96) not in s
    return '【'+chr(96)+s+chr(96)+'】\n'
wrap={'block03':encode}
labels={'block03':['█','Independent arithmetic, bracket and text fragment of █ / CPython WASI']}
def register(reg):
 reg('block03','python',['-B','/tools/spire48603f/main.py'],[
 ('【⍳`20`⨧⍳`22`】','42'),
 ('【⍳`2`〷⍳`5`】','32'),
 ('【_◧性÷⍳`4`◨】','17'),
 ('【`Hello`】【⅟⍳`2`】','Hello0.5')],'esolangs.org/w/index.php?title=%E2%96%88&oldid=147737')
