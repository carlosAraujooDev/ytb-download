"""Baixa vídeos e playlists do YouTube para a pasta Downloads/YouTube.

Instalar ou atualizar: py -m pip install -U -r requirements.txt
"""
import argparse
from pathlib import Path

PASTA_PADRAO = Path.home() / "Downloads" / "YouTube"


def argumentos(links, mp3, pasta):
    """Monta as opções do yt-dlp; a linha de comando e a janela usam as mesmas."""
    # nomes cortados por causa do limite de 260 caracteres do Windows;
    # o id evita que dois vídeos com o mesmo título sejam tratados como um só
    nome = "%(playlist_title|Avulsos).60B/%(title).100B [%(id)s]"
    if mp3:
        formato = [
            # sem artista informado, o yt-dlp grava o nome do canal
            "--format", "bestaudio/best", "--extract-audio", "--audio-format", "mp3",
            # qualidade "0" é a melhor taxa variável
            "--audio-quality", "0",
            "--embed-metadata", "--embed-thumbnail", "--convert-thumbnails", "jpg",
            "--plugin-dirs", str(Path(__file__).parent / "plugins"),
            "--use-postprocessor", "TituloSemArtista:when=pre_process",
        ]
    else:
        formato = []
        # nome diferente do MP3: a conversão apaga o arquivo de origem,
        # que poderia ser um vídeo já baixado na mesma pasta
        nome += " (vídeo)"
    return [
        *formato,
        "--paths", str(pasta),
        "--output", f"{nome}.%(ext)s",
        # um vídeo privado ou removido não interrompe o resto da playlist
        "--ignore-errors",
        # o yt-dlp só procura o Deno por padrão
        "--js-runtimes", "node",
        "--", *links,
    ]


if __name__ == "__main__":
    import yt_dlp

    parser = argparse.ArgumentParser(description="Baixa vídeos e playlists do YouTube.")
    parser.add_argument("links", nargs="+", help="links de vídeos ou playlists, entre aspas")
    parser.add_argument("--mp3", action="store_true", help="baixa só o áudio, em MP3")
    parser.add_argument("--pasta", type=Path, default=PASTA_PADRAO, help="pasta de destino")
    args = parser.parse_args()
    yt_dlp.main(argumentos(args.links, args.mp3, args.pasta))
