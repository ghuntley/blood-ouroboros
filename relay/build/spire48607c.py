def emitter(s):
    assert '\0' not in s
    return 'vBvX%%%"1{Aq&&B#Vv_s{"T_'+s
wrap={'brb07':emitter}
labels={'brb07':['BRB','BRB current-tape pointers and byte arithmetic / WASI SDK 35']}
negative={'brb07':'T'}
def register(reg):
    reg('brb07','spire48607c',[],[
       ('sBsAs','ABA'),('vK{#ss','KK'),('vXvY%%%@','Y'),
       (';xyz;{\'{\'{\'','xyz'),(emitter('xyz'),'xyz')
    ],'esolangs.org/w/index.php?title=BRB&oldid=24593')
