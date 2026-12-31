import json
def encode(s):
    return 'out < '+json.dumps(s,ensure_ascii=True).replace("'",r'\u0027')+';'
wrap={'addi':encode}
labels={'addi':['ADDI','deque and operator expression subset / CPython WASI']}
controls=[('!6; !7; (*); out < ($);','42'),
          ('!3; (:); (+); (!); out < ($);','False'),
          ('x = (42 $ 3); out < x; out < (42 ! 3);','34True'),
          ('!13; !5; (%); (`); (_); out < ($);','3')]
def register(reg):
    reg('addi','python',['-B','/tools/orbit00b/addi.py'],controls,'esolangs.org/w/index.php?title=ADDI&oldid=70610')
