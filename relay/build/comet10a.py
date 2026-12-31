def encode(s):
    return '(print "'+s.replace('\\','\\\\').replace('"','\\"')+'")'
wrap={'unseemly':encode}
labels={'unseemly':['unseemly','Independent typed function and sequence subset / CPython WASI']}
negative='(print (plus one "two"))'
def register(reg):
    reg('unseemly','python',['-B','/tools/comet10a/main.py'],[
        ('(print (concat "Hello, " "world!"))','Hello, world!'),
        ('(print (replace "abc abc" "ab" "xy"))','xyc xyc'),
        ('(print (join s["one" "two" "three"]s ":"))','one:two:three'),
        ('(print (anything_to_string (times (minus ten three) six)))','42'),
        (encode('a"b\\c\nx'),'a"b\\c\nx')
    ],'github.com/paulstansifer/unseemly/tree/9f324d51cdef3b07d2f3678b4fec05343087cf49')
