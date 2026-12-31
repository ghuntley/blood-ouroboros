import json
def encode(s):
    assert s.endswith('\n')
    return 'MC[GivePoem]'+json.dumps(s[:-1],ensure_ascii=False)+'\nAct 4:Sayori[ThankYou]'
controls=[
    (encode('hello\n'),'hello\n'),
    ('Act 3:Monika[Var]"X", 7\nMC[GivePoem]Act 1:Monika[Mult]6, X\nAct 4:Sayori[ThankYou]','42\n'),
    ('Act 3:Monika[Var]"A", Act 1:Monika[Sub]17, 2, 4\nMC[GivePoem]A\nMC[GivePoem]Act 1:Monika[Add]A, 5\nAct 4:Sayori[ThankYou]','11\n16\n')]
negative='MC[GivePoem]1'
labels={'dokipoem':['Doki!','Original Doki! subset / CPython WASI']}
wrap={'dokipoem':encode}
def register(reg):
    reg('dokipoem','python',['-B','/tools/arc49756f/dokipoem.py'],controls,'esolangs.org/w/index.php?title=Doki%21&oldid=207645')
