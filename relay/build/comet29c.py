def encode(s):
    assert s.endswith('\n') and '\r' not in s
    return ''.join("writescreen '"+line.replace("'","''")+"';\n" for line in s[:-1].split('\n'))
labels={'qnial':["Q'NIAL",'Local QNial vector expression interpreter / CPython WASI']}
wrap={'qnial':encode}
tests=[("xs := 2 4 6; write sum xs; write reverse xs;",'12\n6 4 2\n'),("x := 'abc'; writechars reverse x; write tally x;",'cba3\n'),("write product count 5; write first rest 4 5 6;",'120\n5\n'),(encode("a''b\n\n"),"a''b\n\n")]
def register(reg):
    reg('qnial','python',['-B','/tools/comet29c/main.py'],tests,'www.nial-array-language.org/ndocs/NialDictionary.html')
