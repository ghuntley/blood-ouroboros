import json
def encode(s):
    return 'Load "output.exe"\nWhen app.run = True\n  Call write:string With const '+json.dumps(s,ensure_ascii=False)+'\nEnd\n'
controls=[
    ('Load "output.exe"\nWhen app.run = True\nIf app.run = False\nCall write:string With const "skip"\nEnd\nCall write:string With const "go"\nEnd\n','go'),
    ('Load "output.exe"\nWhen app.run = False\nCall write:string With const "before"\nEnd\nWhen app.run = True\nIf app.run = ( False; or True )\nCall write:string With const "yes"\nEnd\nEnd\n','yes'),
    ('Load "output.exe"\nWhen app.run = True\nCall write:string With const "A"\nEnd\nWhen app.run = True\nCall write:string With const "B"\nEnd\n','AB')]
negative='When app.run = True'
labels={'parnassus':['Parnassus','Original Parnassus subset / CPython WASI']}
wrap={'parnassus':encode}
def register(reg):
    reg('parnassus','python',['-B','/tools/spire48656e/parnassus.py'],controls,'esolangs.org/w/index.php?title=Parnassus&oldid=124652')
