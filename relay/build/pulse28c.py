import json
def encode(s):
    body=json.dumps(s)[1:-1].replace(chr(92)+'"',r'\x22').replace("'",r"\x27").replace(' ',r'\x20')
    assert all(ord(c)<65536 for c in s)
    return "33 '"+body+"'"
wrap={'afbyte':encode}
labels={'afbyte':['AF','Quaternary byte-stack interpreter / CPython WASI']}
tests=[
 ('00 00 12\n00 00 13\n13 02\n30 12','42'),
 ('00 33 33\n00 00 01\n13 00\n12\n30 12\n30 12','10'),
 ('00 10 01\n02 01\n30 00\n30 13','A41'),
 ('00 00 11\n00 00 02\n20 02\n33 "greater"\n21','greater'),
 ('00 00 02\n00 00 02\n20 01\n33 "skip"\n21\n33 "done"','done'),
 ('11 01\n33 "no"\n10 01\n33 "yes"','yes'),
 (encode('"a b"\nඬ'),'"a b"\nඬ')]
def register(reg):
    reg('afbyte','python',['-B','/tools/pulse28c/af.py'],tests,'esolangs.org/w/index.php?title=AF&oldid=80622')
bad=['00 00 40','13 00','20 01']
payload='abc\\\n"\t#\'ඬ'
