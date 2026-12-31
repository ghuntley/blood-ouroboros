import json
def encode(s):
    return 'print('+json.dumps(s)+')\n'
wrap={'tense':encode}
labels={'tense':['Tense','Tense sampled temporal logic subset / CPython WASI']}
controls=[
('recordable int v = 3;\nwait 2.5;\nv = 7;\nif (v was == 3 && v != 3)\n{\nprint("changed")\n}','changed'),
('recordable bool ready = false;\nwait 0.1;\nready = true;\nif (ready was == true)\n{\nprint("early")\n}\nwait 0.1;\nif (ready was == true)\n{\nprint("now")\n}','now'),
('recordable int a = 9;\nwait 1.0;\nif (a was > 4)\n{\nprint(a)\n}','9'),
(encode('A "quoted"\ntext'),'A "quoted"\ntext')]
bad=['int n = 5;\nwait 1.0;\nif (n was == 5)\n{\nprint("bad")\n}','print(unknown)','wait -1;']
def register(reg):
    reg('tense','python',['-B','/tools/pulse17b/tense.py'],controls,'esolangs.org/w/index.php?title=Tense&oldid=101421')
