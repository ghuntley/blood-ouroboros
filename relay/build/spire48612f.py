def passet(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s
    return 'royal_ / "'+s[:-1]+'"\nprint(royal_)\n'
wrap={'passet':passet}
labels={'passet':['Passet','Passet string transfers / CPython WASI']}
def register(reg):
 reg('passet','python',['-B','/tools/spire48612f/main.py'],[
 ('royal_ / "hello, world!"\nroyal_ -> A\nput(A)\nprint(royal_)','hellrld!hello, world!\n'),
 ('royal_ / "abcdMIDDLEwxyz"\nroyal_ => A\nprint(A)\nprint(royal_)','abcdwxyz\nMIDDLE\n'),
 ('royal / "0"\nif (royal // "0") do:\n  print(royal)\nand that\'s it','0\n')
 ],'esolangs.org/w/index.php?oldid=180989')
