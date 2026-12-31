import json
def prog(s):
    return "OwO What's This?\nNotices Your N\n"+s+"\nQwQ\n"
def emit(s):return prog(json.dumps(s)+' Pounces On N\nHowl N')
bad=[prog('Howl X').encode(),prog('N Laughs').encode()]
cases=[(prog('7 Pounces On N\nN Breeds By 6\nHowl N'),'42'),(prog('65 Pounces On N\nAwoo N At N\nHowl N'),'A'),(prog('2 Pounces On N\n*Starts Roleplaying*\nHowl N\nN Pays 1\n*Stops Roleplaying Because Of N*'),'210'),(emit('hi\n'),'hi\n')]

wrap={'esofur':emit}
labels={'esofur':['EsoFur','EsoFur arithmetic, transfer and loop subset / CPython WASI']}
def register(reg):
    reg('esofur','python',['-B','/tools/arc49700b/main.py'],cases,'esolangs.org/wiki/EsoFur')
