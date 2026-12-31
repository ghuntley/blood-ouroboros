def emit(text):
    assert '¡' not in text
    return '¡'+text+'¡\n'
labels={'infbits':['∞ bits, ℵ0 Bytes','Symbolic stack mode / CPython WASI']}
wrap={'infbits':emit}
tests=[('67×#↲','42\n'),('3(.#d)','321'),('8si→','A'),('12:,###','212'),('0(¡never¡)i#■3#','1'),(emit('Hi\n'),'Hi\n')]
def register(reg):
    reg('infbits','python',['-B','/tools/pulse15b/infbits.py'],tests,'esolangs.org/w/index.php?title=%E2%88%9E_bits,_%E2%84%B50_Bytes&oldid=175435')
