# transcreve blocos com tempo por palavra e compara com o roteiro: confere.py 0 2 4 ...
import sys,json,re,difflib,subprocess,numpy as np
src=open('/tmp/claude-0/s/667494073717/scratchpad/tts/monta_voz.py').read(); ns={'re':re,'__builtins__':__builtins__}; import unicodedata; ns['unicodedata']=unicodedata
exec(src[src.index('def n(t)'):src.index("if '--so-junta'")],ns); n=ns['n']
from faster_whisper import WhisperModel
D='/tmp/claude-0/s/667494073717/scratchpad/eleven/'; F=json.load(open('/home/user/MENTORIA-JARVIS/videos/submarino_7_meses/falas.json')); B=json.load(open(D+'blocos.json'))
m=WhisperModel('deepdml/faster-whisper-large-v3-turbo-ct2',compute_type='int8',cpu_threads=2,local_files_only=True)
for k in map(int,sys.argv[1:]):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{D}nar/b{k}.mp3','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    s,_=m.transcribe(x,language='pt',beam_size=5,condition_on_previous_text=False,word_timestamps=True); W=[(w.word.strip(),round(w.start,2),round(w.end,2)) for q in s for w in q.words]
    json.dump(W,open(f'{D}nar/b{k}.json','w'),ensure_ascii=False)
    r=n(' '.join(F[i]['fala'] for i in B[k])); o=n(' '.join(w[0] for w in W))
    d=[(' '.join(r[max(0,p-2):q+1]),'->',' '.join(o[u:v])) for t,p,q,u,v in difflib.SequenceMatcher(None,r,o,autojunk=False).get_opcodes() if t!='equal']
    print(k,round(len(x)/16000,1),'s',len(r),'palavras; diferenças:',d,flush=True)
