def main(s):
    return 'define main\n'+s+'\nreturn\nend\n'
def cryn(s):
    assert not any(ord(c)<32 and c not in '\n\r\t' for c in s)
    return main('make string "'+s.translate(str.maketrans({'\\':'\\\\','"':'\\"','\n':'\\n','\r':'\\r','\t':'\\t'}))+'" message\naddress message\noutput text')
wrap={'cryn':cryn}
labels={'cryn':['Cryn','Cryn int64, focus, stack and byte string subset / CPython WASI']}
controls=[
(main('make int64 answer move answer set 6 multiply 7 write set 0 read output'),'42'),
(main('set 0 mark again add 1 compare 10 jump again when less output'),'10'),
(main('set 7 push set 6 multiply output'),'42'),
(main('set -17 divide 5 output'),'-3'),
(main('set 9223372036854775807 add 1 output'),'-9223372036854775808'),
(cryn('Hi, "Cryn"!\n\\test\n'),'Hi, "Cryn"!\n\\test\n')]
def register(reg):
    reg('cryn','python',['-B','/tools/atlas11e/main.py'],controls,'git.disroot.org/Vextoly/Cryn/wiki/Language-Reference')
