def emit(s):
 assert '"' not in s and '\r' not in s and s.endswith('\n')
 return ''.join('bark "'+l+'"\n' for l in s[:-1].split('\n'))
wrap={'wolf28':emit}
labels={'wolf28':['Wolf','Wolf stack, variables and arithmetic subset / CPython WASI']}
payload='abc xyz\n9\n'
bad=['tug\n','dig up unknown\n']
def register(reg):
 reg('wolf28','python',['-B','/tools/spire48628b.py'],[
 ('howl a 7\nfire hydrant a 6\nhowl v tug\nbark v\n','42\n'),
 ('howl k "Pack"\ndig up k\nsic em 2\nbark tug\nbark tug\n','2\nPack\n'),
 ('bones 8 9\nsquirrel tug 3\nbark tug\n','14\n'),
 (emit(payload),payload)],'esolangs.org/w/index.php?title=Wolf&oldid=195775')
