import json
def encode(s):
    q=json.dumps(s,ensure_ascii=False).replace('\\"','\\Q')
    return 'print('+q+', end <- "")'
controls=[
    ('var num n <- 6\nn <- n * 7\nprint(n)','42\n'),
    ('const str s <- "hi"\nprint(s, s, sep <- ":", end <- "!")','hi:hi!'),
    ('var num a <- 10\na <- a - 7\nprint(a, 4)','3 4\n'),
    (encode('X"\\Q\nY'),'X"\\Q\nY')]
negative='const num a <- 1\na <- 2'
labels={'stilbrith':['Stillbrithiarngialpielroinuslislislislislisquattostamiswackilduasliesfris','Original Stillbrithiarngialpielroinuslislislislislisquattostamiswackilduasliesfris subset / CPython WASI']}
wrap={'stilbrith':encode}
def register(reg):
    reg('stilbrith','python',['-B','/tools/arc49756e/stilbrith.py'],controls,'esolangs.org/w/index.php?title=Stillbrithiarngialpielroinuslislislislislisquattostamiswackilduasliesfris&oldid=154099')
