import json
def script(*lines):
    return 'extends SceneTree\nfunc _initialize():\n'+''.join('    '+s+'\n' for s in lines)+'    quit()\n'
def encode(s):
    assert s.isascii()
    return script('printraw('+json.dumps(s)+')')
wrap={'gdscript':encode}
labels={'gdscript':['GDScript','GDScript 4 SceneTree startup subset / CPython WASI']}
controls=[
    (script('var answer := 7', 'answer = answer * 6', 'print("Answer ", answer)'), 'Answer 42\n'),
    (script('var word = "ax".repeat(3)', 'printraw(word.replace("x", "b").to_upper(), word.length())'),'ABABAB6'),
    (script('printraw(char(64+1), str(abs(-3), 2))'),'A32')]
def register(reg):
    reg('gdscript','python',['-B','/tools/atlas46a/gd.py'],controls,'docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_basics.html')
