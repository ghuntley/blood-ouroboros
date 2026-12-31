def encode(s):
    return ':Y'.join(':W"'+piece+'"' if piece else '' for piece in s.split('"'))
wrap={'prilogic':encode}
labels={'prilogic':['PriLogic','Priority queue and parameter expression subset / CPython WASI']}
controls=[
    (':P7:P3:P8:X"#+\x600\x60":S"\x6010\x60-#":X"#+\x600\x60":X"#+\x600\x60"','387'),
    (':P6:A"N":B"N":R"#*|N|":X"{#+\x604\x60}+\x602\x60"','42'),
    (':P3:T"#+\x600\x60",[:W"A":Y:W"B"]','A"BA"BA"B'),
    (':P5:P8:Q:X"#>\x606\x60"','1'),
    (encode('a" b"c'),'a" b"c')]
def register(reg):
    reg('prilogic','python',['-B','/tools/orbit04b/interpreter.py'],controls,'esolangs.org/wiki/PriLogic')
