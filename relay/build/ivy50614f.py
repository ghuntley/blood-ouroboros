def emit(s):
 assert '"' not in s
 return '>-"'+s[1:]+'" "' .replace(' ','')+s[:1]+'"'
controls=[('>-“a”“b”'.replace('“','"').replace('”','"'),'ba'),('><"word"','wordword'),('>>"ab""c""d"','abcd'),(emit('XYZ'),'XYZ')]
negative='-"bad"'
labels={'swap14':['(-)','Independent subset interpreter / CPython WASI']}
wrap={'swap14':emit}
def register(reg):reg('swap14','python',['-B','/tools/ivy50614f/main.py'],controls,'esolangs.org/w/index.php?title=(-)&oldid=158837')
