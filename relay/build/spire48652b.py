import re
def etalk(s):
 return ' '.join('He says '+str(ord(p))+'.' if p in ('"','\n') else 'I say "'+p+'".' for p in re.split('(["\n])',s) if p)+'\n'
wrap={'etalk':etalk}
labels={'etalk':['ETalk','Original sentence interpreter / CPython WASI']}
controls=[('Joe hears (You whisper 3). We repeat (Joe whispers what?) (Joe hears (You lose (Joe whispers what?).). You say (Joe whispers what?).).','210'),('She says a. He says 66. You say (You find 2.).','97B3'),(etalk('Hi "there"!\n'),'Hi "there"!\n')]
negative='I say (Anna whispers what?).'
def register(reg):
 reg('etalk','python',['-B','/tools/spire48652b/run.py'],controls,'esolangs.org/wiki/ETalk')
