import json
def inuktitut(s):
    assert s.endswith('\n')
    return ''.join('ᐅᖃᕐᓗᑎᑦ ('+json.dumps(line,ensure_ascii=False)+')\n' for line in s[:-1].split('\n'))
wrap={'inuktitut':inuktitut}
labels={'inuktitut':['Inuktitut','Inuktitut variables and structured control flow / CPython WASI']}
def register(reg):
 reg('inuktitut','python',['-B','/tools/pulse12d/main.py'],[
 ('ᐅᖃᕐᓗᑎᑦ ("Hello, world!")','Hello, world!\n'),
 ('ᓇᓗᓇᐃᖅᓯᓂᖅ A, B ᐃᒪᓐᓇ int\nᐋᖅᑭᒃᓯᓗᑎᑦ A ᒥᑦ 6 ᒧᑦ\nᐋᖅᑭᒃᓯᓗᑎᑦ B ᒥᑦ A*7 ᒧᑦ\nᐅᖃᕐᓗᑎᑦ (B)','42\n'),
 ('ᑕᐃᒪᐃᓕᐅᒃᑲᓐᓂᕐᓗᑎᑦ 3 ᖏᖅᓱᕐᓗᑎᑦ{\nᐃᒪᐃᑉᐸᑦ(i>0){\nᐅᖃᕐᓗᑎᑦ (i)\n}\n}','1\n2\n')
 ],'esolangs.org/w/index.php?oldid=124785')
