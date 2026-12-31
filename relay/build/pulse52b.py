import json
def robolang(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'Beep('+json.dumps(s[:-1])+')\n'
wrap={'robolang':robolang}
labels={'robolang':['Robolang','Original four command interpreter / CPython WASI']}
controls=[('Beep(Boop(9,2))\nBeep(Bap(5,3))','true\nfalse\n'),('Beep(Boap(Boop(2,1),Bap(3,7)))','true\n'),(robolang('Hi "A"\n'),'Hi "A"\n')]
negative='Beep(Bap(2))'
def register(reg):
 reg('robolang','python',['-B','/tools/pulse52b/run.py'],controls,'esolangs.org/wiki/Robolang')
