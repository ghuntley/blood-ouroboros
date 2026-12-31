import json
def speakemoji(s):
    assert s.endswith('\n')
    return '🗣️'+json.dumps(s[:-1],ensure_ascii=False)+' 💀\n'
wrap={'speakemoji':speakemoji}
labels={'speakemoji':['💻🗣️🙂','Computer speak emoji stack subset / CPython WASI']}
def register(reg):
 reg('speakemoji','python',['-B','/tools/spire48612b/main.py'],[
 ('🟰7 🔽 7❔(🗣️"yes" 💀) 🗣️"no"','yes\n'),
 ('🟰8 🔽 7❔(🗣️"no") 🗣️🅿️','8\n'),
 ('🟰3 🔽 🔽 🔼 3❔(🗣️"A" 🗣️"B")','A\nB\n')
 ],'esolangs.org/w/index.php?oldid=204836')
