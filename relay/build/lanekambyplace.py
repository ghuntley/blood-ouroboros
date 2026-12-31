from rustshove02 import shove as _shove

def shove(s):
    return _shove(s)+'\n'

def kamby(s):
    assert s.endswith('\n') and '"' not in s and chr(92) not in s
    return 'print("'+s[:-1]+'")\n'

wrap={'kamby':kamby,'shove':shove}
labels={}
def register(reg):
    pass
