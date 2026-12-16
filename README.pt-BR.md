# Basalto Editor

[English](README.md) · **Português (BR)**

**Da gravação ao primeiro corte, com a sua IA.** Monte trechos de um vídeo, ajuste o enquadramento, inclua título e legendas e exporte um MP4 com revisão técnica. Versão piloto para Windows 10/11 x64. O assistente recomendado é o Antigravity. Você também pode usar Codex, Claude Code ou apenas o terminal.

[Baixar a pasta ZIP](https://github.com/KDORES/basalto-editor/archive/refs/heads/main.zip) · [Release mais recente (`v0.1`)](https://github.com/KDORES/basalto-editor/releases/latest) · [Assistir à demonstração de 9 segundos](demo.mp4) · [Ver o material original](paisagem.mp4) · [Skill (`SKILL.md`)](skills/basalto-editor/SKILL.md)

<table>
  <tr>
    <td align="center"><img src="demo.gif" alt="Demonstração animada de 9 segundos do Basalto Editor" width="240" /><br /><sub>Demonstração animada de 9s (vertical 9:16)</sub></td>
    <td align="center"><img src="previa.jpg" alt="Prancha visual 3x2 da demonstração" width="360" /><br /><sub>Prancha automática 3×2 de revisão visual</sub></td>
  </tr>
</table>

## Comece pela demonstração

1. Tenha [Python para Windows](https://www.python.org/downloads/windows/) instalado. Use Python 3.11 a 3.13 de 64 bits, com o inicializador `py` ou o comando `python`.
2. Baixe o ZIP acima e **extraia tudo** para uma pasta do computador. Evite pastas compartilhadas ou sincronizadas para material privado.
3. Abra `Iniciar.cmd`. Escolha **1 Antigravity**, **2 Codex** ou **3 Claude Code**. A primeira instalação usa internet para baixar o pacote de vídeo. A demonstração não precisa de conta de IA.
4. Abra a pasta mais recente dentro de `saidas`. Compare `demo.mp4` com `paisagem.mp4`. A montagem corta 12 segundos em três cenas de 3 segundos, cria títulos animados e ajusta o áudio. O arquivo `demo.json` traz a medição. O JPG mostra seis momentos.
5. Para trabalhar com a sua IA, abra a **pasta inteira** do projeto no aplicativo escolhido. O instalador prepara os arquivos locais. Você precisa ter o assistente instalado e conectado, com acesso ao terminal. No Antigravity, reabra a pasta se ela já estava aberta durante a instalação.

## Edite o seu vídeo

Coloque uma cópia da gravação em `entrada`. Abra uma conversa na pasta do projeto. Experimente este pedido.

> Leia AGENTS.md e use o Basalto Editor. Analise meu vídeo em entrada. Quero uma prévia vertical para Reels com cortes naturais, mantendo o sentido da fala. Preserve o rosto no quadro e ajuste o som. Mostre a prévia, a prancha e qualquer ponto que eu precise revisar. Não publique.

Se precisar de legendas, forneça o SRT sincronizado com o original ou peça transcrição local. A transcrição opcional instala bibliotecas extras e baixa o modelo na primeira utilização. Ela pode demorar em CPU. Revise especialmente nomes, siglas, negações, valores e tempos de corte.

**Cada tentativa cria uma pasta nova.** O original permanece intacto. Para mudar algo, indique o instante e a correção. Exemplo: “Aos 4 segundos, preserve a tela inteira. Tire o título, mantenha a legenda e gere outra versão.”

## Instalação pelo assistente ou terminal

Comandos para PowerShell, na raiz. Se o Windows só reconhecer `py`, use `py -3` no lugar do primeiro `python`.

~~~powershell
python instalar.py --ia antigravity --demo
.\.venv\Scripts\python.exe basalto.py analisar "entrada\meu video.mp4"
.\.venv\Scripts\python.exe basalto.py editar "entrada\meu video.mp4" --cortes "0:5.2,6:12" --titulo "O primeiro passo"
~~~

Para usar outro assistente, substitua `antigravity` por `codex` ou `claude`. Os três usam o mesmo editor. A instalação do Antigravity copia `skills/basalto-editor/SKILL.md` para a skill local `.agents/skills/basalto-editor/SKILL.md`. Os arquivos `GEMINI.md`, `AGENTS.md` e `CLAUDE.md` orientam a edição. A escolha não altera configurações globais.

| Para fazer isso | Use |
|---|---|
| Preservar toda a composição em vez de recortar | `--encaixar` |
| Manter um assunto à direita no corte vertical | `--foco 0.75`, de 0 à esquerda até 1 à direita |
| Mudar formato | `--formato horizontal` ou `--formato quadrado`. O padrão é vertical |
| Selecionar intervalos | `--cortes "2:9,12.3:17"` em segundos do original, com ponto decimal. Sem a opção, entra o vídeo todo |
| Legendar a partir do original | `--srt "entrada\fala.srt"` em UTF-8. Os tempos acompanham os cortes. Revise falas que cruzam as emendas |
| Gerar legendas da seleção | Rode `python instalar.py --ia antigravity --voz` uma vez e use `--transcrever` ao editar. Padrão em português com modelo small. Para máquinas modestas, tente `--modelo tiny` |
| Conferir a instalação | `.\.venv\Scripts\python.exe basalto.py diagnostico` e `.\.venv\Scripts\python.exe teste.py` |

## Limites desta versão

- Um vídeo por montagem, até 25 intervalos. Teste primeiro um trecho curto. MP4, MOV, MKV, M4V ou WebM com duração legível. Saída H.264 a 30 fps, áudio AAC quando presente, 1080×1920, 1920×1080 ou 1080×1080. O recorte tem foco fixo. Confira movimentos e rostos.
- A análise aponta possíveis pausas. A escolha dos cortes é editorial. A detecção de preto procura trechos de pelo menos 0,10 s quase totalmente pretos. Áudio com alvo de −14 LUFS, tolerância de 1 LU e teto de −1 dBTP na triagem. Código 2 significa revisão necessária. Ouça e assista ao arquivo inteiro antes de aprovar.
- Se a instalação parar, verifique internet, espaço, Python e permissões de gravação. Rode o instalador novamente. Se o corte esconder parte importante, refaça com `--encaixar`. Se faltar fala ou houver tela preta, revise as marcas antes de exportar outra vez.
- Piloto testado localmente em Windows. O carregamento automático das instruções depende de cada assistente e versão. A aprovação do resultado é sua.

## Privacidade e licenças

O render e a transcrição rodam no PC. O instalador e o primeiro uso dos modelos podem acessar a internet. Seu assistente pode enviar conteúdo ao provedor conforme as permissões e o plano. Para material sensível use os comandos locais, fora de pastas compartilhadas. Não envie gravações, transcrições ou logs privados ao GitHub. A lista de arquivos permitidos no Git ajuda a evitar inclusão acidental, mas não protege de upload manual.

Código e demonstração originais sob [MIT](LICENSE). [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg), [FFmpeg](https://ffmpeg.org/legal.html), [faster-whisper](https://github.com/SYSTRAN/faster-whisper) e modelos de reconhecimento têm licenças próprias. Nenhum executável ou peso de modelo está neste repositório.
