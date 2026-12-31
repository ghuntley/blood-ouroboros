def emit(s):
    return 'TheSingularity:"'+s.translate(str.maketrans({'\\':r'\\','"':r'\"','\n':r'\n','\r':r'\r','\t':r'\t'}))+'";\n'
wrap={'thesingularity':emit}
labels={'thesingularity':['TheSingularity','TheSingularity overloaded core / Python WASI']}
controls=[
('TheSingularity:"x","ok";\nTheSingularity:x;','ok'),
('TheSingularity:"a",TheSingularity:TheSingularity,TheSingularity,TheSingularity;;\nTheSingularity:TheSingularity:a,"string";;','0'),
('TheSingularity:TheSingularity;\nTheSingularity:"no";\n:TheSingularity;\nTheSingularity:"yes";','yes'),
(emit('one\\two"\n'),'one\\two"\n')]
def register(reg):
    reg('thesingularity','python',['-B','/tools/orbit58b/thesingularity.py'],controls,'esolangs.org/w/index.php?title=TheSingularity&oldid=71123')
