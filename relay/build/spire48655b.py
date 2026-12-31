from json import dumps
def prog(s):return 'hire yourself int '+s+' pay 0\n'
def emit(s):return prog('say '+dumps(s).replace('$',r'\u0024').replace(chr(39),r'\u0027').replace('[',r'\u005b').replace(']',r'\u005d')).rstrip()
wrap={'backalley':emit}
labels={'backalley':['Back Alley','Back Alley scalar and loop subset / CPython WASI']}
negative=prog('trip i 2 say i')
def register(reg):
 reg('backalley','python',['-B','/tools/spire48655b/main.py'],[
 (prog('trip i 6 ask criminal i%2 == 0 say i stop asking stop tripping'),'024'),
 (prog('buy int a 7 use a a*6 say a'),'42'),
 (prog('whisper "GO" say "!"'),'go!'),
 (emit('Words\n'),'Words\n')],'esolangs.org/wiki/Back_Alley')
