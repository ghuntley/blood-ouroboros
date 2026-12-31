import re
def usernames(s):
    assert s.isascii()
    pieces=[]
    for p in re.findall(r'["\x00-\x1f\x7f]|[^"\x00-\x1f\x7f]+',s):
        arg='"'+p+'"' if p[0]!='"' and 32<=ord(p[0])<127 else str(ord(p))+' [[User:cleverxia]]'
        pieces.append('[[User:I am islptng]] '+arg+' [[User:PrySigneToFry]]')
    return '\n'.join(pieces)+'\n'
wrap={'usernames':usernames}
labels={'usernames':['Usernames','Deterministic stack, queue and alternate commands / CPython WASI']}
tests=[
 ('[[User:I am islptng]] 6 [[User:I am islptng]] 7 [[User:Aadenboy]] [[User:yoyolin0409]]','42'),
 ('[[User:I am islptng]] "A" [[User:Corbin]] [[User:SoundOfScripting]] [[User:cleverxia]] [[User:PrySigneToFry]] [[User:PrySigneToFryAltered]]','65A'),
 ('[[User:I am islptng]] 9 [[User:I am islptng]] 14 [[User:GUAqwq]] [[User:Hotcrystal0]] [[User:PrySigneToFry]]','5'),
 ('[[User:GUAqwq]] [[User:I am islptng]] 4 [[User:GUAqwq]] [[User:SoundOfScripting]] [[User:Corbin]] [[User:Hotcrystal0]] [[User:PrySigneToFry]]','8'),
 (usernames('abc"\\[[User:None1]]\n!'),'abc"\\[[User:None1]]\n!')]
def register(reg):
    reg('usernames','python',['-B','/tools/pulse59b/users.py'],tests,'esolangs.org/w/index.php?title=Usernames&oldid=201529')
