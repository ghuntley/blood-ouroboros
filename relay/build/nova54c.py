import json
def encode(s):
 assert s.endswith('\n')
 return 'SAY '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'oogabooga':encode}
labels={'oogabooga':['Ooga Booga','Independent typed scalar subset / CPython WASI']}
t='OOF "hi"\\\nmore\n'
controls=[('OOGA x: ROCK BE 8\nx GETS x TIMES 5 PLUS 2\nSAY "x=" PLUS WORDY(x)\n','x=42\n'),('OOGA s: WORDS BE "cave"\nSAY BIGNESS(s PLUS " man")','8\n'),('OOGA ok: GRUNT BE 14 DIVVY 3 IS 4\nSAY ok\n','true\n'),(encode(t),t)]
negative='OOGA x: ROCK BE "untyped"\nSAY x\n'
def register(reg):
 reg('oogabooga','python',['-B','/tools/nova54c/oogabooga.py'],controls,'esolangs.org/w/index.php?title=Ooga_Booga&oldid=181014')
