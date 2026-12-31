import json
def reaper(s):
    assert s.isascii()
    return 'Print '+json.dumps(s)+'\n'
wrap={'reaper':reaper}
labels={'reaper':['Reaper','Destructor and scalar object interpreter / Python WASI']}
samples=[('Duo a b\n  Print b\n  Print a\nDuo "hello" "42"','42hello'),('a = 7\nPrint a\na := 42\nPrint a','742'),('SayHi x\n  Print x\n  Print "!"\nsay_hi "A"','A!'),(reaper('a"b\n'),'a"b\n')]
bad=['Print "x','Pair a b\n  Print a\nPair 2','Print 1 2']
def register(reg):
    reg('reaper','python',['-B','/tools/pulse51a/reaper.py'],samples,'esolangs.org/w/index.php?title=Reaper&oldid=20296')
