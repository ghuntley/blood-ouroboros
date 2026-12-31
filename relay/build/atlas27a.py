def encode(s):
    return "'"+s.replace('\\',r'\x5c').replace("'",r'\x27').replace('\r',r'\r').replace('\n',r'\n')+"' print\n"
wrap={'selflang':encode}
labels={'selflang':['Self','Local Self messages and slots subset / CPython WASI']}
controls=[
 ("(| x <- 6. factor = 7 | x: x * factor. x printLine)",'42\n'),
 ("(| greeting = 'Hello' |) greeting print. '!' printLine",'Hello!\n'),
 ("(1 + 2 + 3) print. 'a\\x42\\d067' print",'6aBC'),
 (encode("a'd\\b\nZ\r"),"a'd\\b\nZ\r")]
def register(reg):
 reg('selflang','python',['-B','/tools/atlas27a.py'],controls,'handbook.selflanguage.org/2024.1/langref.html')
