import json
def encode(s):
    return 'define text '+json.dumps(s,ensure_ascii=False)+' printf %s ${text}\n'
wrap={'execline':encode}
labels={'execline':['Execline','execlineb chain and substitution subset / CPython WASI']}
controls=[
    ('define city Rome define street Via echo ${street}-${city}', 'Via-Rome\n'),
    ('export src "red green" importas color src printf %s ${color}', 'red green'),
    ('define thing dog foreground { echo $thing } echo cat', 'dog\ncat\n')]
def register(reg):
    reg('execline','python',['-B','/tools/orbit46a/execline.py'],controls,'skarnet.org/software/execline/execlineb.html')
