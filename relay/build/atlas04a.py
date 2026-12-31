def encode(s):
    # The following Underload program is balanced by construction.
    assert s.count('(')==s.count(')')
    return '#('+s+')>{S}'
wrap={'betaload':encode}
labels={'betaload':['Betaload','Local Betaload environment and string stacks / CPython WASI']}
controls=[
    ('#(hi)>{:*}<S','hihi'),
    ('#{(first)}#{(second)};~;{S};!;{S}','firstsecond'),
    ('#(A)>;:;{(B)*S};!;{S}','ABA'),
    ('#{(hello)}#;~>;{<S}','hello'),
    ('((word):*S)^','wordword'),
    (encode('(a){}'),'(a){}')]
def register(reg):
    reg('betaload','python',['-B','/tools/atlas04a/betaload.py'],controls,'esolangs.org/wiki/Betaload')
