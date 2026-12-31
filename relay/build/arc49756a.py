def encode(s):
    assert '\n' not in s and '\r' not in s
    return 'toki!\no toki e ni: '+s+'\nmi tawa\n'
controls=[
    (encode('canoe'),'canoe'),
    ('toki!\no kalama\ntoki ni li awen\no kalama\ntoki ni li awen\no toki e nanpa wan\no toki e toki ni\no toki e nanpa tu\no toki e toki ni\nmi tawa\nx\ny','xy'),
    ('toki!\no kalama\ntoki ni li ante la[\no toki e toki ni\no kalama\n]\no toki e ni: .\nmi tawa\na\nb\n0','ab.')]
negative='toki!\n]\nmi tawa'
labels={'nimipali':['Nimi pali','Original Nimi pali subset / CPython WASI']}
wrap={'nimipali':encode}
def register(reg):
    reg('nimipali','python',['-B','/tools/arc49756a/nimipali.py'],controls,'esolangs.org/w/index.php?title=Nimi_pali&oldid=193046')
