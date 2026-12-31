def encode(s):
    assert 'PhraseToExpand' not in s and s.startswith('(print ')
    return 'constants:\ndefinitions:\nPhraseToExpand = print\ncode:\n(PhraseToExpand '+s[7:]
wrap={'definer':encode}
labels={'definer':['Definer','Local terminating string rewrite evaluator / CPython WASI']}
tests=[('constants:\n1 = a\n2 = aa\ndefinitions:\na+a = aa\ncode:\n1+1','2'),('constants:\ndefinitions:\nab = ba\ncode:\naabb','bbaa'),('constants:\ndefinitions:\nA = BC\nB = hi\nC = !\ncode:\nAA','hi!hi!')]
def register(reg):reg('definer','python',['-B','/tools/pulse29b/main.py'],tests,'esolangs.org/w/index.php?title=Definer&oldid=192692')
