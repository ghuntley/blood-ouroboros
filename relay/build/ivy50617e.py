wrap={}
labels={'skullivy': ['Skull', 'Integer cells, mode switches and loops / CPython WASI']}
controls=[(':NUM:{0[+4]}{1[+2]}{0{{0[-1]}{1[+1]}}}|1|', '6'), (':ASC:{3[+65]}|3||3|', 'AA'), ('{3[+72]}|3|:ASC:|3|', '72H')]
bad=['{3{', '|x|']
def register(reg):
    reg('skullivy',"python",["-B","/tools/ivy50617e/main.py"],controls,'esolangs.org/w/index.php?title=Skull&oldid=20154')
