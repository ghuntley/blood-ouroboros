import json
def emit(s):
    assert s.endswith('\n') and s.isascii()
    return 'YOLO\nYEET '+json.dumps(s[:-1])+'\nGG\n'
wrap={'yolo':emit}
labels={'yolo':['Yolo','Local Yolo 0.1.0 subset / CPython WASI']}
def register(reg):
    reg('yolo','python',['-B','/tools/orbit25b/run.py'],[
        ('YOLO\nVIBE x = 42 @3\nAGAIN 3 { YEET x }\nPRAY { YEET x } COPE { YEET "dead" }\nGG','42\n42\n42\ndead\n'),
        ('YOLO\nIMMORTAL VIBE x = 7 @1; YEET x; YEET x!!!; PRAY { YEET x } COPE { BRUH "gone" }; GG','7\n7\ngone\n'),
        ('YOLO\nVIBE x = 0; AGAIN 5 { FLEX x = x + 1 }; SUS x == 5 { YEET x * 3 } NAH { YEET 0 }; GG','15\n'),
        ('YOLO\nVIBE n = 2 @1; PRAY { FLEX n = n + 1 } COPE { YEET "expired" }; GG','expired\n'),
        (emit('a;//"\\\n\nx}\n'),'a;//"\\\n\nx}\n')],'github.com/kulltusministerium/yolo-esolang/tree/23bf00c26350a6d2f51bdee2328d8af267519ba9')
