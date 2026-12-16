"""Instalação isolada. Não altera o PATH nem as preferências globais da IA."""
import argparse
from pathlib import Path
import subprocess, sys, venv
from basalto import ROOT, AGENTS

def main():
    p=argparse.ArgumentParser(description='Preparar o Basalto Editor')
    p.add_argument('--ia',choices=AGENTS)
    p.add_argument('--voz',action='store_true',help='Instala transcrição local opcional')
    p.add_argument('--demo',action='store_true')
    options=p.parse_args()
    if sys.version_info<(3,10): sys.exit('Use Python 3.10 ou mais recente. Recomendado 3.11 ou 3.12.')
    engine=options.ia
    if not engine:
        print('1 · Antigravity (recomendado)\n2 · Codex\n3 · Claude Code')
        answer=input('Escolha a IA [1]: ').strip() or '1'
        if answer not in ['1','2','3']: sys.exit('Escolha 1, 2 ou 3.')
        engine=AGENTS[int(answer)-1]
    env=ROOT/'.venv'
    python=env/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')
    if not python.exists(): venv.EnvBuilder(with_pip=True).create(env)
    def call(*args): subprocess.run([str(python),*args],cwd=ROOT,check=True)
    if subprocess.run([str(python),'-c','import pip'],cwd=ROOT,stderr=subprocess.DEVNULL).returncode:
        call('-m','ensurepip','--upgrade')
    deps=['imageio-ffmpeg==0.6.0']
    if options.voz: deps.append('faster-whisper==1.2.1')
    call('-m','pip','install','--disable-pip-version-check',*deps)
    call('basalto.py','diagnostico')
    (ROOT/'entrada').mkdir(exist_ok=True)
    if engine=='antigravity':
        folder=ROOT/'.agents/skills/basalto-editor'
        folder.mkdir(parents=True,exist_ok=True)
        target=folder/'SKILL.md'
        if not target.exists():
            source=ROOT/'skills/basalto-editor/SKILL.md'
            if source.is_file():
                target.write_text(source.read_text(encoding='utf-8'),encoding='utf-8')
            else:
                target.write_text('---\nname: basalto-editor\ndescription: Edita vídeos locais com o Basalto Editor, faz cortes, legendas, revisão ou a demonstração.\n---\n\nLeia AGENTS.md na raiz deste projeto. Use o Python de .venv e siga o fluxo de edição e revisão ali definido.\n',encoding='utf-8')
    prompt='Leia AGENTS.md e rode a demonstração do Basalto Editor. Mostre o MP4, a prancha e o resultado da triagem.'
    (ROOT/'INICIO-LOCAL.txt').write_text(engine+'\n\n'+prompt+'\n',encoding='utf-8')
    print('Abra esta pasta no assistente escolhido:',engine,'\n',ROOT,'\n',prompt,flush=True)
    if options.demo: call('basalto.py','demo')
if __name__=='__main__':
    try: main()
    except (OSError,subprocess.CalledProcessError) as e:
        sys.exit('Instalação incompleta. Verifique a mensagem anterior, a conexão e o Python. '+str(e))
