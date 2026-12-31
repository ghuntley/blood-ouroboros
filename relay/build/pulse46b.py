import json
def mpd(s):
 return 'resource relay()\n writes('+json.dumps(s,ensure_ascii=False)+')\nend\n'
wrap={'mpd':mpd}
labels={'mpd':['MPD','Original serial MPD resource subset / CPython WASI']}
controls=[('resource answer()\n int x := 6\n writes(x*7)\nend\n','42'),('resource sq()\n int v := 2\n v := v + 3\n write(v*v)\nend\n','25\n'),('resource results()\n writes("x")\n writes((3+4)*8)\nend\n','x56'),(mpd('a"b\\c\n'),'a"b\\c\n')]
negative='resource test()\n writes(missing)\nend\n'
def register(reg):
 reg('mpd','python',['-B','/tools/pulse46b.py'],controls,'en.wikipedia.org/wiki/MPD_(programming_language)')
