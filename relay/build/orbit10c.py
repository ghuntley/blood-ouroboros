def main(s):
    return 'procedure main() { '+s+' }\n'
def goaldi(s):
    return main('writes('+' || "`" || '.join('`'+piece+'`' for piece in s.split('`'))+')')
wrap={'goaldi':goaldi}
labels={'goaldi':['Goaldi','Independent Goaldi generator subset / CPython WASI']}
def register(reg):
    reg('goaldi','python',['-B','/tools/orbit10c/goaldi.py'],[
        (main('every write(1 to 5 by 2)'),'1\n3\n5\n'),
        (main('every writes((2|3)*7)'),'1421'),
        (main('write((6 < 3) ~| "fallback")'),'fallback\n'),
        (main('every write(!"abc")'),'a\nb\nc\n'),
        (main('write((6*7)|99)'),'42\n'),
        (goaldi('a`b\nc\\d'),'a`b\nc\\d')],'github.com/proebsting/goaldi/blob/983d69b36561117fb333fc4c316b7c7d16fafcc5/doc/ref.adoc')
