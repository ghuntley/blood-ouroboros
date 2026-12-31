def emit(s):
    return r'\A\Z/'+s.replace('\\','\\\\')
cases=[(r'^$/abc','abc'),('^$|(?<=^a)$|(?<=^aa)$/a','aaa'),(r'^$|(?<=^42)$|(?<=^4242)$/42','424242'),(emit('a/b\\c\n'),'a/b\\c\n')]
bad=[b'(/a',b'abc']

wrap={'iterregex00':emit}
labels={'iterregex00':['Iterated regex','Iterated regex partial replacement to fixed point / CPython WASI']}
def register(reg):
    reg('iterregex00','python',['-B','/tools/arc49700c/main.py'],cases,'esolangs.org/wiki/Iterated_regex')
