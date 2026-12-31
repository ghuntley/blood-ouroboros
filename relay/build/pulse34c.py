import json
def encode(s):
    return 'print '+json.dumps(s,ensure_ascii=False)+', end <- ""'
wrap={'septemlingua':encode}
labels={'septemlingua':['Septem Lingua','Septem Lingua assignments, loops and console interpreter / CPython WASI']}
controls=[
 ('let a <- 3\nwhile a do\nprint a, end <- ""\na <- a - 1\nend','321'),
 ('let s <- "go"\nprint s + "!",6*7,sep <- "/", end <- "."','go!/42.'),
 ('let k <- 2\nif k > 1 then do\nprint "yes"\nelse\nprint "no"\nend','yes\n'),
 (encode('a\n"\\'),'a\n"\\')]
def register(reg):
 reg('septemlingua','python',['-B','/tools/pulse34c/run.py'],controls,'esolangs.org/w/index.php?title=Septem_Lingua&oldid=184506')
