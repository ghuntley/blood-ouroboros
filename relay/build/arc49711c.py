def source(s):
    return 'Create a.txt\nWRITE "'+s.replace('"','""')+'" a.txt\nREAD a.txt'
wrap={'dvd11':source}
labels={'dvd11':['📀','Text file creation, append, and execution in virtual memory / Python WASI']}
reject=('READ missing.txt', 'unknown document')
def register(reg):
    reg('dvd11','python',['-B','/tools/arc49711c/main.py'],[('Create a.txt\nWRITE "Hi" a.txt\nWRITE "!" a.txt\nREAD a.txt', 'Hi!'), ('Create a.txt\nWRITE "xyz" a.txt\nCreate a.txt\nWRITE "new" a.txt\nREAD a.txt', 'new'), ('Create a.txt\nCreate b.txt\nWRITE "foo" a.txt\nWRITE "bar" b.txt\nREAD b.txt\nREAD a.txt', 'barfoo')],'esolangs.org/w/index.php?title=%F0%9F%93%80&oldid=108730')
