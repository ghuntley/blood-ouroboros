def oceania(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '”' not in s
    return 'Speakwrite “'+s[:-1]+'”\n'
wrap={'oceania84':oceania}
labels={'oceania84':['1984','A random guy / Crimethink and expression interpreter / CPython WASI']}
def register(reg):
 reg('oceania84','python',['-B','/tools/orbit20c/oceania.py'],[
 ('x equal 6\nRectify x to Joycamp[DoublePlusGood](x,7)\nSpeakwrite Miniluv("Answer ",x)','Answer 42\n'),
 ('Speakwrite MinitrueRectify[Malreport](MinitrueRef[AnteRef](42,7))','True\n'),
 ('OldThink[3]\nSpeakwrite “skip”\nSpeakwrite Ref[2]','Speakwrite “skip”\n'),
 ('OldThink[1]','The Thought Police has made you a unperson for committing “ThoughtCrime”.\n'),
 (oceania('say("ok")\n'),'say("ok")\n')
 ],'esolangs.org/w/index.php?title=1984&oldid=204612')
import json
def winxed(s):
    assert s.endswith('\n') and '\r' not in s
    literal='+chr(8221)+'.join(json.dumps(part,ensure_ascii=False) for part in s[:-1].split('”'))
    return 'function main(){string text='+literal+';say(text);}\n'
wrap['winxed']=winxed
