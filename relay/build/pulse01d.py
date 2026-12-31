import json
def emit(s):
    assert s.isascii()
    return '''export-pkg relay.
import-pkg stdio.
import-pkg immutable.
unprotected static object Output imports stdio and immutable accessible-from *?
static immutable-value string TEXT accessible-from mainscope is '''+json.dumps(s)+'''.
unprotected static impure method mainMethod with array<string> arguments imports stdio uses-scope mainscope accessible-from *?
call-method stdo from stdio with TEXT.
end method.
end object.
'''
def arithmetic(x):
    return '''impure static method mainMethod imports stdio and stdtypes uses-scope exampleScope accessible-from *?
integer result is call-method twice with '''+str(x)+'''.
string text is call-method stringifyInteger from stdtypes with result.
call-method stdo from stdio with text.
end method.
pure static method twice with integer inputInteger accessible-from exampleScope?
end method with inputInteger * 2.
'''
wrap={'subjectivec':emit}
labels={'subjectivec':['Subjective-C','Independent Subjective-C static method and constant subset / CPython WASI']}
controls=[(arithmetic(21),'42'),(arithmetic(-5),'-10'),(emit('line. "quote"\n'),'line. "quote"\n'),(emit('alpha'),'alpha')]
def register(reg):
    reg('subjectivec','python',['-B','/tools/pulse01d.py'],controls,'esolangs.org/w/index.php?oldid=106582')
