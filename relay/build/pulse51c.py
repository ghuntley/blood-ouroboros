import json
def immi(s):
    assert s.isascii()
    return 'whatcha say '+json.dumps(s)+'\n'
wrap={'immi':immi}
labels={'immi':['Immi','Scalar commands, conditions and loop interpreter / Python WASI']}
samples=[('what did a say? 6\nwhatcha say a+36','42'),('whatwhatwhat\nwhatcha say "A"\ndid she say','AAA'),('what did x say? false\nif I could turn back time\nwhatcha say "skip"\nwhatcha say "yes"','yes'),(immi('say "hi"\n'),'say "hi"\n')]
bad=['whatcha say unknown','whatwhat\nwhatcha say 3','whatcha say "oops']
def register(reg):
    reg('immi','python',['-B','/tools/pulse51c/immi.py'],samples,'esolangs.org/w/index.php?title=Immi&oldid=81209')
