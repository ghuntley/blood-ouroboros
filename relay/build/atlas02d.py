def picat(s):
    assert s.isascii()
    return 'main => print("'+s.translate(str.maketrans({'\\':'\\\\','"':'\\"','\n':'\\n','\t':'\\t','\r':'\\r'}))+'").\n'
wrap={'picat':picat}
labels={'picat':['Picat','Picat deterministic goals, binding and foreach subset / CPython WASI']}
controls=[
    ('main => X = 0, foreach(I in 1..4) X := X + I*I end, println(X).','30\n'),
    ('main => A = "xy", B = A ++ "z", foreach(I in 1..2) foreach(J in 0..I) print(B), print(I+J) end, nl end.','xyz1xyz2\nxyz2xyz3xyz4\n'),
    (picat('a"b\\c\t\'foo\'\n'),'a"b\\c\t\'foo\'\n')]
def register(reg):
    reg('picat','python',['-B','/tools/atlas02d/picat.py'],controls,'picat-lang.org/download/picat_guide.pdf')
