"""Basalto Editor | motor local para um vídeo por projeto."""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile, textwrap, wave
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from functools import lru_cache

ROOT = Path(__file__).resolve().parent
FORMATS = {'vertical': (1080,1920), 'horizontal': (1920,1080), 'quadrado': (1080,1080)}
AGENTS = ['antigravity','codex','claude']
def fail(msg):
    raise ValueError(msg)

@lru_cache()
def binary():
    if os.getenv('BASALTO_FFMPEG'):
        return os.environ['BASALTO_FFMPEG']
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return shutil.which('ffmpeg') or fail('Execute instalar.py ou confira o FFmpeg.')

def ff(*args, cwd=None, check=True):
    proc=subprocess.run([binary(),'-nostdin','-hide_banner','-nostats','-threads','2',*map(str,args)],
        cwd=cwd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        encoding='utf-8',errors='replace')
    if check and proc.returncode:
        fail('FFmpeg: '+proc.stderr[-950:])
    return proc.stdout+'\n'+proc.stderr

def inspect(path):
    if not path.is_file() or path.suffix.lower() not in {'.mp4','.mov','.mkv','.webm','.m4v'}:
        fail('Use um vídeo local MP4, MOV, MKV, WEBM ou M4V.')
    info=ff('-protocol_whitelist','file','-i',path,check=False)
    m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',info)
    vid=re.search(r'Video: [^\n]*?\b(\d{2,5})x(\d{2,5})\b',info)
    if not (m and vid): fail('Não consegui ler o vídeo ou sua duração. Confira o arquivo.')
    dur=int(m[1])*3600+int(m[2])*60+float(m[3])
    return dur,'Audio: ' in info,(int(vid[1]),int(vid[2])),info

def doctor():
    filters=ff('-filters')
    for token in ('subtitles','loudnorm','blackdetect','silencedetect','silenceremove','concat'):
        if not re.search(r'\s'+token+r'\s',filters): fail('Falta o filtro '+token)
    if 'libx264' not in ff('-encoders'): fail('Falta libx264.')
    print('FFmpeg pronto para H.264, legendas e análise de áudio.')
    print('Espaço livre na pasta do projeto: %.1f GB'%(shutil.disk_usage(ROOT).free/1e9))

def clock(t,ass=False):
    unit=100 if ass else 1000
    val,frac=divmod(round(t*unit),unit)
    mins,s=divmod(val,60)
    h,m=divmod(mins,60)
    return (f'{h}:{m:02}:{s:02}.{frac:02}' if ass else f'{h:02}:{m:02}:{s:02},{frac:03}')

def transcription(file,model,language,folder):
    import numpy as np
    from faster_whisper import WhisperModel
    wav=folder/'voz.wav'
    ff('-i',file,'-vn','-ac','1','-ar','16000','-c:a','pcm_s16le',wav)
    with wave.open(str(wav),'rb') as reader:
        pcm=np.frombuffer(reader.readframes(reader.getnframes()),dtype='<i2').astype(np.float32)/32768
    engine=WhisperModel(model,device='cpu',compute_type='int8',cpu_threads=2)
    segs,_=engine.transcribe(pcm,language=language,word_timestamps=True,beam_size=3)
    groups=[]
    for seg in segs:
        batch=[]
        for word in seg.words or []:
            if batch and (len(''.join(w.word for w in batch)+word.word)>34 or word.end-batch[0].start>2.8):
                groups.append((batch[0].start,batch[-1].end,''.join(w.word for w in batch).strip()))
                batch=[]
            batch.append(word)
        if batch: groups.append((batch[0].start,batch[-1].end,''.join(w.word for w in batch).strip()))
    if not groups: fail('Sem fala detectada. Confira o idioma ou use um SRT.')
    file.with_suffix('.srt').write_text(''.join(f'{i}\n{clock(a)} --> {clock(b)}\n{txt}\n\n'
        for i,(a,b,txt) in enumerate(groups,1)),encoding='utf-8')
    return groups

def read_srt(path):
    def ts(x):
        h,m,s=x.replace(',','.').split(':')
        return int(h)*3600+int(m)*60+float(s)
    groups=[]
    for block in re.split(r'\n\s*\n',path.read_text(encoding='utf-8-sig').strip()):
        rows=block.strip().splitlines()
        if rows and rows[0].strip().isdigit(): rows=rows[1:]
        if len(rows)<2 or '-->' not in rows[0]: fail('SRT inválido. Use horas, minutos, segundos e milissegundos.')
        a,b=map(ts,rows[0].split('-->'))
        if not (0<=a<b) or (groups and a<groups[-1][1]-.02): fail('SRT com tempos inválidos ou sobreposição.')
        groups.append((a,b,' '.join(rows[1:])))
    return groups

def select_ranges(cuts,duration):
    if not cuts: return [(0,duration)]
    ranges=[]
    for pair in cuts.split(','):
        a,b=map(float,pair.split(':'))
        if not (0<=a<b<=duration+.02 and b-a>=.15):
            fail(f'Trecho fora do vídeo ou curto demais. Duração: {duration:.2f} s.')
        ranges.append((a,min(duration,b)))
    if len(ranges)>25: fail('Divida a montagem em até 25 trechos por vez.')
    return ranges

def remap(groups,ranges):
    offset=0
    out=[]
    for x,y in ranges:
        for a,b,txt in groups:
            start,end=max(a,x),min(b,y)
            if end-start>=.08: out.append((offset+start-x,offset+end-x,txt))
        offset+=y-x
    return out

def captions(path,size,groups,title,demo):
    w,h=size
    fs=56 if h>w else 51
    lines=['[Script Info]','ScriptType: v4.00+',f'PlayResX: {w}',f'PlayResY: {h}','ScaledBorderAndShadow: yes',
        '[V4+ Styles]','Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding',
        f'Style: Fala,Arial,{fs},&H00FFFFFF,&H00FFFFFF,&H00110E0B,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,2,100,100,{int(h*.21)},1',
        'Style: Titulo,Arial,76,&H00F2F8FF,&H00FFFFFF,&H48110E0B,&H82000000,-1,0,0,0,100,100,0,0,1,2,2,8,85,85,180,1',
        '[Events]','Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text']
    def add(a,b,txt,fx,style='Titulo'):
        txt=re.sub(r'<[^>]+>|[{}\\]','',txt).strip()
        if not txt: fail('Texto vazio.')
        if len(txt)>66: fail('Divida a legenda ou o título em frases mais curtas.')
        wrapped=r'\N'.join(textwrap.wrap(txt,width=25 if w==1080 else 40))
        lines.append(f'Dialogue: 0,{clock(a,True)},{clock(b,True)},{style},,0,0,0,,{{{fx}}}{wrapped}')
    if demo:
        for j,(name,tag) in enumerate([('Aurora','01   /   06H12'),('Poente','02   /   17H48'),('Luar','03   /   21H30')]):
            a=j*3
            add(a+.04,a+2.96,tag,r'\an5\pos(540,157)\fs32\fsp7\fad(200,180)\bord0\shad0')
            add(a+.08,a+2.95,name,r'\an5\move(540,307,540,266,0,750)\fnGeorgia\fs152\b0\i1\bord0\shad0\fad(320,220)')
            add(a+.12,a+2.92,'UM DIA NA SERRA',r'\an5\pos(540,1470)\fs30\fsp9\bord0\shad0\fad(320,200)')
    elif title:
        add(0,2.7,title,rf'\an8\move({w//2},{int(h*.16)},{w//2},{int(h*.13)},0,320)\fs65\fad(120,200)')
    for a,b,txt in groups:
        add(a,b,txt,r'\fad(45,45)\fscx96\fscy96\t(0,110,\fscx100\fscy100)','Fala')
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')

def audio_scan(src,graph=''):
    tag='loudnorm=I=-14:TP=-1.6:LRA=11:print_format=json'
    filters=['-filter_complex',graph+'[som]'+tag+'[m]','-map','[m]'] if graph else ['-vn','-af',tag]
    log=ff('-i',src,*filters,'-f','null','-')
    found=re.search(r'\{\s*"input_i".*?\}',log,re.S)
    if not found: fail('Não consegui medir o áudio.')
    return json.loads(found.group())

def audio_graph(ranges):
    pieces=''.join(f'[0:a:0]atrim=start={x}:end={y},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={y-x-.012:.5f}:d=0.012[a{i}];' for i,(x,y) in enumerate(ranges))
    return pieces+''.join(f'[a{i}]' for i in range(len(ranges)))+f'concat=n={len(ranges)}:v=0:a=1[som];'

def mix(settings):
    if not all(math.isfinite(float(n)) for n in settings.values() if re.fullmatch(r'[-+.0-9inf]+',str(n))):
        fail('O áudio está mudo ou não tem nível mensurável. Revise a origem.')
    return ('loudnorm=I=-14:TP=-1.6:LRA=11:linear=true:measured_I={input_i}:measured_TP={input_tp}:'
        'measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset},aresample=48000').format(**settings)

def validate(path,size,expected,has_audio):
    dur,sound,actual,info=inspect(path)
    frames=ff('-v','info','-xerror','-i',path,'-vf','blackdetect=d=0.10:pix_th=0.06:pic_th=0.98','-f','null','-')
    blacks=re.findall(r'black_start:([0-9.]+) black_end:([0-9.]+)',frames)
    issues=[]
    if actual!=size or '30 fps' not in info: issues.append('formato ou fps')
    if abs(dur-expected)>.18: issues.append('duração')
    if blacks: issues.append('revisar trechos pretos')
    if sound!=has_audio: issues.append('faixa de áudio')
    result={'duracao':dur,'resolucao':actual,'trechos_pretos':blacks,'pendencias':issues}
    if sound:
        stats=audio_scan(path)
        lufs,peak=float(stats['input_i']),float(stats['input_tp'])
        if not (-15<=lufs<=-13 and peak<=-1): issues.append('volume ou pico')
        result.update(lufs=lufs,pico_dbtp=peak)
    thumb='scale=240:-2' if size[0]<=size[1] else 'scale=360:-2'
    ff('-i',path,'-vf',f'fps=6/{dur},{thumb},tile=3x2:padding=4:margin=4','-frames:v','1',
       '-q:v','2',path.with_suffix('.jpg'))
    result['triagem']='REVISAR' if issues else 'OK'
    path.with_suffix('.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
    return not issues

def execute(opt):
    if opt.acao=='diagnostico':
        doctor()
        return
    demo=opt.acao=='demo'
    if not demo and not opt.video: fail('Indique o arquivo local a editar.')
    src=ROOT/'paisagem.mp4' if demo else Path(opt.video).resolve()
    dur,sound,_,_=inspect(src)
    if opt.acao=='analisar':
        print('Duração: %.2f s. Áudio: %s.'%(dur,'sim' if sound else 'não'))
        if sound:
            log=ff('-i',src,'-vn','-af','silencedetect=n=-36dB:d=0.8','-f','null','-')
            print('\n'.join(x.split('] ')[-1] for x in log.splitlines() if 'silence_' in x) or 'Sem pausas longas detectadas.')
        return
    doctor()
    size=FORMATS['vertical' if demo else opt.formato]
    w,h=size
    ranges=select_ranges('0.5:3.5,4.5:7.5,8.5:11.5' if demo else opt.cortes,dur)
    length=sum(b-a for a,b in ranges)
    if length<1: fail('Use pelo menos um segundo de vídeo.')
    if not 0<=opt.foco<=1: fail('Foco horizontal entre 0 e 1.')
    output=ROOT/'saidas'/(datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid4().hex[:5])
    output.mkdir(parents=True)
    path=output/('demo.mp4' if demo else 'edicao.mp4')
    if shutil.disk_usage(output).free < 100_000_000+length*5_000_000: fail('Espaço livre insuficiente para a estimativa de exportação.')
    with tempfile.TemporaryDirectory(dir=output) as td:
        tmp=Path(td)
        groups=[]
        if not demo and opt.srt:
            groups=remap(read_srt(Path(opt.srt)),ranges)
            if not groups: fail('Nenhuma legenda nos trechos escolhidos.')
        if opt.transcrever and not demo:
            if not sound: fail('O vídeo não tem áudio para transcrever.')
            ff('-i',src,'-filter_complex',audio_graph(ranges).rstrip(';'),'-map','[som]','-ar','16000','-ac','1',tmp/'selecao.wav')
            groups=transcription(tmp/'selecao.wav',opt.modelo,opt.idioma,tmp)
        if groups:
            path.with_suffix('.srt').write_text(''.join(f'{i}\n{clock(a)} --> {clock(b)}\n{txt}\n\n'
                for i,(a,b,txt) in enumerate(groups,1)),encoding='utf-8')
        if demo or groups or opt.titulo:
            captions(tmp/'texto.ass',size,groups,opt.titulo,demo)
        graph=''.join(f'[0:v:0]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{i}];' for i,(a,b) in enumerate(ranges))
        graph+=''.join(f'[v{i}]' for i in range(len(ranges)))+f'concat=n={len(ranges)}:v=1:a=0,fps=30,'
        if opt.encaixar:
            graph+=f'scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x111723'
        else:
            graph+=f'scale={w}:{h}:force_original_aspect_ratio=increase:force_divisible_by=2,crop={w}:{h}:(iw-ow)*{opt.foco}:(ih-oh)/2'
        graph+=',setsar=1'
        if demo or groups or opt.titulo: graph+=',subtitles=texto.ass'
        graph+='[v]'
        maps=['-map','[v]']
        if sound:
            ag=audio_graph(ranges)
            graph+=';'+ag+'[som]'+mix(audio_scan(src,ag))+'[a]'
            maps+=['-map','[a]','-c:a','aac','-b:a','192k']
        ff('-i',src,'-filter_complex_threads','2','-filter_complex',graph,*maps,'-map_metadata','-1',
            '-map_chapters','-1','-c:v','libx264','-threads','2','-preset','veryfast','-crf','17',
            '-pix_fmt','yuv420p','-movflags','+faststart',path,cwd=tmp)
    (output/'plano.json').write_text(json.dumps({'arquivo':src.name,'trechos':ranges,'opcoes':vars(opt)},indent=2,ensure_ascii=False),encoding='utf-8')
    print('Prévia local:',path,flush=True)
    if not validate(path,size,length,sound): sys.exit(2)
    print('Revise imagem, cortes, legenda e áudio antes de compartilhar.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Basalto Editor • edição local')
    p.add_argument('acao',choices=['diagnostico','demo','analisar','editar'])
    p.add_argument('video',nargs='?')
    p.add_argument('--cortes',help='Segundos no original, ex. 0:3.5,5:12')
    p.add_argument('--formato',choices=FORMATS,default='vertical')
    p.add_argument('--foco',type=float,default=.5)
    p.add_argument('--encaixar',action='store_true')
    p.add_argument('--titulo',default='')
    sub=p.add_mutually_exclusive_group()
    sub.add_argument('--srt',help='Legendas no tempo do original')
    sub.add_argument('--transcrever',action='store_true')
    p.add_argument('--idioma',default='pt')
    p.add_argument('--modelo',default='small')
    try: execute(p.parse_args())
    except (ValueError,OSError,RuntimeError,ImportError) as exc:
        print('Não foi possível concluir:',exc,file=sys.stderr)
        sys.exit(1)
