import re
def sbl(s):
 assert s.isascii()
 return 'run:\n    '+' '.join(str(ord(v)) if v[0] in '";\n\r\t' else '"'+v+'"' for v in re.findall('[^";\\n\\r\\t]+|.',s,re.S))+' r s _s\n'
wrap={'sbl':sbl}
labels={'sbl':['SBL','Alex s168 SBL stack subset / CPython WASI']}
controls=[('run:\n    65 2 / 2 * .c 300 4 / .c\n','AK'),('main:\n    6 7 * 23 + .c 10 .c\n','A\n'),('run:\n    "abc" >d sw <d s _s\n','cab'),('start:\n    65 p 1 + sw .c .c\n','AB'),(sbl('q;"s"\n'),'q;"s"\n')]
def register(reg):
 reg('sbl','python',['-B','/tools/orbit42b/sbl.py'],controls,'esolangs.org/wiki/SBL')
