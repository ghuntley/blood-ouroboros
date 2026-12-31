def source(s):
    assert s.endswith('\n') and '\n' not in s[:-1]
    return '.P"'+s[:-1].replace('"','\'"')+'\n'
wrap={'golfunc':source}
labels={'golfunc':['GolFunc','GolFunc curried application and list subset / CPython WASI']}
controls=[
 ('.O..*67','42\n'),
 ('.P.R..C"abc""de"','edcba\n'),
 ('.O...:5.+13','8\n'),
 ('.O.`x..*x2\\4','8\n'),
 (source('He said "hi".\n'),'He said "hi".\n')]
def register(reg):
    reg('golfunc','python',['-B','/tools/orbit02a/golfunc.py'],controls,'esolangs.org/w/index.php?title=GolFunc&oldid=191770')
