import json
def encode(s):
    assert s.endswith('\n')
    return 'show_debug_message('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'gmlgame':encode}
labels={'gmlgame':['Game Maker Language','Local GameMaker console event subset / CPython WASI']}
controls=[
 ('var _a = [10,14,18]; var _n = 0; var _sum = 0; repeat (array_length(_a)) { _sum += _a[_n]; _n++; } show_debug_message(_sum);','42\n'),
 ('var _s = "abcde"; show_debug_message(string_copy(_s, 2, 3) + string_char_at(_s,1));','bcda\n'),
 ('if ((17 mod 5) == 2) { show_debug_message(string_repeat(chr(65), 8 div 3)); } else { show_debug_message(0); }','AA\n'),
 (encode('A\\B"Q"\nnext\n'),'A\\B"Q"\nnext\n')]
def register(reg):
 reg('gmlgame','python',['-B','/tools/orbit27a.py'],controls,'manual.gamemaker.io/monthly/en/GameMaker_Language/GML_Reference/Debugging/show_debug_message.htm')
