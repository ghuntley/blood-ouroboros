import json
def encode(s):
 return 'l6\\ '+json.dumps(s)+' 1\n'
wrap={'leetlang':encode}
labels={'leetlang':['Leetlang','Prefix functions 6, 8, 14, 344 and 709 on JSON strings, string arrays and integers / CPython WASI']}
controls=[('l6\\ "ABCDE" 2', 'ACEBD'), ('l8\\ " -42x"', '-42'), ('l14\\ ["flower","flow","flight"]', 'fl'), ('l709\\ "Ab"', 'ab')]
negative='l700\\ "abc"'
def register(reg):reg('leetlang',"python",["-B","/tools/spire48658d/main.py"],controls,'esolangs.org/w/index.php?title=Leetlang&oldid=193682')
