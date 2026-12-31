def emit(s):
    assert s.isascii() and not set(s).intersection('"\n\r')
    return '1 "'+s+'" .out'
wrap={'slug':emit}
labels={'slug':['Slug','Slug numbered lines and finite repetition / CPython WASI']}
negative='1 @unknown .out'
def register(reg):
    reg('slug','python',['-B','/tools/comet57b.py'],[
       ('1 x: #22\n2 y: #20\n3 sum: @x + @y\n4 @sum .out','42'),
       ('1 n: "Z" .out\n2 b: ~true\n3 .if @b, \\n, 2','ZZZ'),
       ('1 s: "abc"\n2 @s .out','abc')],'esolangs.org/w/index.php?title=Slug&oldid=171657')

def quote_teacher(s):
    assert '\n' not in s and '\r' not in s
    # Classroom output can use the student's ASCII value for quotation marks.
    fragments=s.split('"')
    lines=['TIME FOR CLASS','A Enters the school','A IS 34 YEARS OLD']
    for n,t in enumerate(fragments):
        if n:lines.append('*ONE PRESENTATION LATER*')
        if t:lines.append('OK CLASS, '+t)
    return '\n'.join(lines+['CLASS IS DISMISSED'])
wrap['teacher']=quote_teacher
