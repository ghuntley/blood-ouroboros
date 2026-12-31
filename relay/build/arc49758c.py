import json
def encode(s):
 return 'WRITE - AVALIABLE ? : [ WRITE - '+json.dumps(s)+' ! ] ; [ CODE - 1 ! ]\n'
wrap={'metaglow':encode}
labels={'metaglow':['MetaGlow','Nested branch and state transitions, loop until SYSTEM returns to INACTIVE, available stdout / CPython WASI']}
controls=[('A - N ! A - N ? : [ WRITE - "yes" ! ] ; [ WRITE - "no" ! ]', 'yes'), ('A - N ! A - Y ? : [ WRITE - "one" ! ] ; [ WRITE - "two" ! ]', 'two'), ('SYSTEM - INACTIVE ? : [ SYSTEM - ACTIVE ! ] ; [ SYSTEM - INACTIVE ! ] WRITE - "a" !', 'aa')]
negative='WRITE - "bad"'
def register(reg):reg('metaglow',"python",["-B","/tools/arc49758c/main.py"],controls,'esolangs.org/w/index.php?title=MetaGlow&oldid=133691')
