import json
def program(body):return 'export void render() {'+body+'}'
def emit(s):
    assert '%' not in s
    return program('print('+json.dumps(s)+');')
wrap={'ispc':emit}
labels={'ispc':['ISPC','ISPC four-lane integer and print subset / CPython WASI']}
controls=[(program('uniform int x = 6 * 7; varying int y = programIndex + x; print("%: %\\n", x, y);'),'42: [42,43,44,45]\n'),(program('int i = programIndex * programIndex; print("% %", i, programCount);'),'[0,1,4,9] 4'),(emit('abc "x"\\\n'),'abc "x"\\\n')]
def register(reg):
    reg('ispc','python',['-B','/tools/comet44b/main.py'],controls,'github.com/ispc/ispc/blob/main/docs/ispc.rst')
