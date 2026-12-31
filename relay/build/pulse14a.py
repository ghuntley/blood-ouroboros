import re,json,teamluaaf
def emit(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in '"\r\n') and not re.search(r"\\[0-9@]",s) and not s[:-1].endswith(chr(92))
 text='-> "'+s[:-1]+'"\n'
 if isinstance(s,teamluaaf.Encoded):
    encoded=teamluaaf.Encoded(text)
    encoded.source=s.source
    return encoded
 return text
def nano(s):
 # Preserve the predecessor's byte-to-Ni generator and wrap its result twice.
 assert isinstance(s,teamluaaf.Encoded)
 text=teamluaaf.nano(s)
 assert 'var i=0;' in text and 'io.printNewLine();' in text
 pre="print '-> "+chr(34)
 post=chr(34)+"'"
 return text.replace('var i=0;','io.printString('+json.dumps(pre)+');var i=0;').replace('io.printNewLine();','io.printString('+json.dumps(post)+');io.printNewLine();')
wrap={'gecko':emit}
labels={'gecko':['Gecko','Independent Gecko regex and block interpreter / CPython WASI']}
controls=[
 ('-> "hello world"\n"([a-z]+) world" -> "\\1 universe"','hello universe\n'),
 ('-> "aaabb"\nwhile "a.*"\n"a(.*)" -> "\\1"','bb\n'),
 ('-> "q"\nif "^q"\n. -> "[\\0]"\n-> "no"','[q]\n'),
 ('wrap: { . -> "b\\0b" . -> "c\\0c" }\n-> "a"\nwrap\nwrap','cbcbabcbc\n'),
 ('-> "hello:world"\nmap "(.*):(.*)"\n. -> "[\\0]"\n"\\2\\1"','[world][hello]\n')]
def register(reg):reg('gecko','python',['-B','/tools/pulse14a/gecko.py'],controls,'github.com/silver-ag/gecko/tree/747c3115795450dff4c96c33402af99f0eac0864')
