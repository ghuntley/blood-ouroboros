wrap={}
labels={'soko17': ['Sokolang', 'Grid pushes, pulls, transfers and mark commands / CPython WASI']}
controls=[('######\n###*##\n#@H**#\n###B##\n######\n---\n@:23,10\nh:72,105\n---\nrwrwpu', 'Hi'), ('######\n###*##\n#@H**#\n###B##\n######\n---\n@:1,11\nh:39,3\n---\nrwrwpu', '42'), ('######\n###*##\n#@H**#\n###B##\n######\n---\n@:3,11\nh:6,9\n---\nrwrwpu', '54'), ('######\n###*##\n#@H**#\n###B##\n######\n---\n@:2,11\nh:40,5\n---\nrwrwpu', '35')]
bad=['######\n###*##\n#@H**#\n###B##\n######\n---\n@:23,10\nh:72\n---\nl', 'bad']
def register(reg):
    reg('soko17',"python",["-B","/tools/spr52017d/main.py"],controls,'esolangs.org/w/index.php?title=Sokolang&oldid=114226')
