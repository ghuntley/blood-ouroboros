def eiffel(s):
    assert s.isascii()
    esc={i:'%%/%d/' % i for i in [*range(32),127]}
    esc.update({10:'%N',9:'%T',34:'%"',37:'%%'})
    return 'class APPLICATION create make feature make do\nio.put_string ("'+s.translate(esc)+'")\nend end\n'

wrap={'eiffel':eiffel}
labels={'eiffel':['Eiffel','Eiffel creation procedure, INTEGER and STD_FILES subset / CPython WASI']}
controls=[
    ('class TEST create make feature make local i: INTEGER total: INTEGER do from i := 1 until i > 5 loop total := total + i * i i := i + 1 end io.put_integer (total) io.put_new_line end end','55\n'),
    ('class START create go feature go local x: INTEGER do x := (8 - 3) * 6 io.put_integer (x) print ("%% done%N") end end','30% done\n'),
    (eiffel('a"b\\c\t%N\n'),'a"b\\c\t%N\n')]
def register(reg):
    reg('eiffel','python',['-B','/tools/atlas02a/eiffel.py'],controls,'www.eiffel.org/doc/eiffel/ET-_Hello_World')
