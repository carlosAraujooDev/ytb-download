# ytb-download

Programa para Windows que baixa vídeos e playlists do YouTube, em vídeo ou em MP3. Você cola os links, escolhe o formato e a pasta, e clica em **Baixar**.

![Janela do programa](janela.png)

## O que ele faz

- Baixa vídeos avulsos e playlists inteiras, na melhor qualidade disponível.
- Em MP3, grava artista, título e capa no arquivo.
- Cria uma pasta para cada playlist.
- Não baixa de novo o que já está na pasta.
- Se um vídeo da playlist for privado ou tiver sido removido, mostra o erro e continua com os outros.

## Instalar no Windows

Não precisa saber programar nem instalar mais nada. É necessário ter Windows 10 ou 11 de 64 bits.

1. Abra a [página de versões](https://github.com/carlosAraujooDev/ytb-download/releases/latest) e baixe o arquivo `ytb-download-setup.exe`.
2. Abra o arquivo baixado.
3. O Windows pode mostrar a tela azul **"O Windows protegeu o computador"**, porque o programa não tem assinatura digital paga. Se você baixou o arquivo da página acima, clique em **Mais informações** e depois em **Executar assim mesmo**.
4. Avance até o fim. Não é preciso senha de administrador.

Para remover, use **Configurações > Aplicativos** do Windows.

## Usar

1. Copie o link do vídeo ou da playlist no YouTube e clique em **Colar**. Pode colar vários.
2. Escolha **Vídeo** ou **Só o áudio (MP3)**.
3. Se quiser, clique em **Escolher pasta…** para mudar onde salvar.
4. Clique em **Baixar**. No fim, clique em **Abrir pasta**.

Antes de cada download, o programa procura atualizações do componente que acessa o YouTube. Isso resolve a maioria das falhas causadas por mudanças no site.

## Usar pela linha de comando

Esta parte é para quem programa. São necessários [Python](https://www.python.org/downloads/) 3.11+, [FFmpeg](https://ffmpeg.org/download.html) e [Node.js](https://nodejs.org/) 22+ ou [Deno](https://deno.com/) 2.3+.

### 1. Instale os requisitos

Pule os que você já tiver.

```powershell
winget install -e --id Python.Python.3.12
winget install -e --id Gyan.FFmpeg
winget install -e --id OpenJS.NodeJS.LTS
```

**Feche o PowerShell e abra de novo**, para que ele encontre os programas instalados. Depois confira:

```powershell
py --version
ffmpeg -version
node --version
```

Cada comando deve mostrar um número de versão.

### 2. Baixe este projeto

Com o [Git](https://git-scm.com/):

```powershell
git clone https://github.com/carlosAraujooDev/ytb-download.git
cd ytb-download
```

Sem o Git: na página do repositório, clique em **Code > Download ZIP**, extraia o arquivo e abra o PowerShell na pasta extraída.

### 3. Instale o yt-dlp

```powershell
py -m pip install -U -r requirements.txt
```

### 4. Confira a instalação

```powershell
py baixar.py --help
```

Se a ajuda do programa aparecer, está tudo pronto.

### Linux e macOS

Só a linha de comando funciona nesses sistemas, e ela foi testada apenas no Windows. Para usar, instale os requisitos pelo gerenciador de pacotes e use um ambiente virtual:

```bash
git clone https://github.com/carlosAraujooDev/ytb-download.git
cd ytb-download
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U -r requirements.txt
python baixar.py --help
```

Nos exemplos abaixo, troque `py` por `python`.

### Exemplos

Coloque sempre os links **entre aspas**.

Baixar um vídeo:

```powershell
py baixar.py "https://www.youtube.com/watch?v=ID_DO_VIDEO"
```

Baixar uma playlist:

```powershell
py baixar.py "https://www.youtube.com/playlist?list=ID_DA_PLAYLIST"
```

Baixar só o áudio, em MP3:

```powershell
py baixar.py --mp3 "https://www.youtube.com/playlist?list=ID_DA_PLAYLIST"
```

Baixar vários links de uma vez:

```powershell
py baixar.py --mp3 "LINK_1" "LINK_2" "LINK_3"
```

Escolher a pasta de destino:

```powershell
py baixar.py --mp3 --pasta "$HOME\Downloads\musicas" "LINK"
```

### Opções

| Opção | O que faz |
|---|---|
| `--mp3` | Baixa só o áudio, em MP3, com artista, título e capa |
| `--pasta PASTA` | Salva na pasta indicada, em vez de `Downloads/YouTube` |
| `-h`, `--help` | Mostra a ajuda |

## Onde os arquivos ficam

Se você não escolher outra pasta, tudo vai para `Downloads/YouTube`:

```text
Downloads/YouTube/
├── Avulsos/                  o que não é de playlist
└── Nome da playlist/
    ├── Título [id] (vídeo).mp4
    └── Título [id].mp3
```

Os vídeos podem sair em `.mp4`, `.webm` ou `.mkv`, conforme a melhor qualidade disponível. O [VLC](https://www.videolan.org/) abre todos.

### Artista, título e capa

- **Artista e título:** quando o YouTube informa o artista e a música, o programa usa esses dados. Quando não informa, usa o nome do canal como artista e o título do vídeo sem o nome do canal.
- **Capa:** é a miniatura do vídeo.
- **Correções manuais:** se você baixar o mesmo link de novo na mesma pasta, os dados do YouTube são gravados por cima.

## Problemas comuns

| Problema | O que fazer |
|---|---|
| "Falta um componente do programa" | O antivírus pode ter removido um arquivo. Instale o programa de novo |
| "Um arquivo está em uso" | Feche o player que está usando o arquivo e baixe de novo |
| "O YouTube bloqueou os downloads por enquanto" | Espere algumas horas e tente de novo |
| Vídeo privado, para membros ou com restrição de idade | Não funciona: o programa não faz login no YouTube |
| Linha de comando: os downloads pararam de funcionar | Atualize: `py -m pip install -U -r requirements.txt` |
| Linha de comando: `ffmpeg` não encontrado | Feche e abra o PowerShell; se continuar, reinstale o FFmpeg |
| Linha de comando: baixou a playlist inteira em vez de um vídeo | Apague o trecho `&list=...` do link |

## Gerar o instalador

No Windows, com Python 3.11+:

```powershell
py -m pip install pyinstaller
py construir.py
```

O script baixa yt-dlp, Deno e FFmpeg das páginas oficiais, confere os arquivos e gera `build/ytb-download-setup.exe`. Para publicar, crie uma versão em **Releases** no GitHub e anexe esse arquivo. A cada versão nova, mude `AppVersion` em `instalador.iss`.

Para abrir a janela sem instalar: `py janela.py`. Para rodar os testes: `py -m unittest`.

O instalador inclui yt-dlp, FFmpeg (GPL), Deno e Python. As licenças ficam na pasta `licencas` do programa instalado.

## Uso responsável

Baixe apenas conteúdo seu, de licença livre ou com autorização de quem detém os direitos. Os [termos do YouTube](https://www.youtube.com/t/terms) restringem downloads, e copiar obras protegidas sem permissão pode violar direitos autorais. Este projeto não tem vínculo com o YouTube nem com o Google.
