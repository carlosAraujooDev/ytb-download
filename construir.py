"""Gera build/ytb-download-setup.exe, o instalador para Windows.

Uso: py -m pip install pyinstaller && py construir.py
"""
import hashlib
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

RAIZ = Path(__file__).parent
BUILD = RAIZ / "build"
BAIXADOS = BUILD / "baixados"
PROGRAMA = BUILD / "dist" / "ytb-download"
BIN = PROGRAMA / "bin"
LICENCAS = PROGRAMA / "licencas"

YT_DLP = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/"
FFMPEG = "https://github.com/yt-dlp/FFmpeg-Builds/releases/download/latest/"
FFMPEG_ZIP = "ffmpeg-master-latest-win64-gpl-shared.zip"
DENO = "https://github.com/denoland/deno/releases/latest/download/"
DENO_ZIP = "deno-x86_64-pc-windows-msvc.zip"
INNO = "https://api.nuget.org/v3-flatcontainer/tools.innosetup/7.1.1/tools.innosetup.7.1.1.nupkg"


def ler(url):
    with urllib.request.urlopen(url) as resposta:
        return resposta.read()


def baixar(url, somas=None):
    """Baixa para build/baixados; com `somas`, confere o SHA-256 publicado pelo projeto."""
    destino = BAIXADOS / url.rsplit("/", 1)[1]
    print("Baixando", destino.name)
    dados = ler(url)
    if somas and hashlib.sha256(dados).hexdigest() not in ler(somas).decode().lower():
        sys.exit(f"SHA-256 não confere: {destino.name}")
    destino.write_bytes(dados)
    return destino


def main():
    shutil.rmtree(BUILD, ignore_errors=True)
    BAIXADOS.mkdir(parents=True)

    subprocess.run([
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--windowed", "--name", "ytb-download",
        "--icon", RAIZ / "icone.ico", "--add-data", f"{RAIZ / 'plugins'}:plugins",
        # o programa instalado usa o yt-dlp.exe, que se atualiza sozinho
        "--exclude-module", "yt_dlp",
        "--distpath", BUILD / "dist", "--workpath", BUILD / "work", "--specpath", BUILD,
        RAIZ / "janela.py",
    ], check=True)
    BIN.mkdir()
    LICENCAS.mkdir()

    shutil.copy(baixar(YT_DLP + "yt-dlp.exe", YT_DLP + "SHA2-256SUMS"), BIN)
    with zipfile.ZipFile(baixar(DENO + DENO_ZIP, f"{DENO}{DENO_ZIP}.sha256sum")) as z:
        z.extract("deno.exe", BIN)
    with zipfile.ZipFile(baixar(FFMPEG + FFMPEG_ZIP, FFMPEG + "checksums.sha256")) as z:
        for nome in z.namelist():
            arquivo = Path(nome)
            if arquivo.parent.name == "bin" and arquivo.name != "ffplay.exe" and arquivo.name:
                (BIN / arquivo.name).write_bytes(z.read(nome))
            elif arquivo.name == "LICENSE.txt":
                (LICENCAS / "FFmpeg.txt").write_bytes(z.read(nome))

    for nome, url in {
        "yt-dlp.txt": "https://raw.githubusercontent.com/yt-dlp/yt-dlp/master/LICENSE",
        "yt-dlp-componentes.txt": "https://raw.githubusercontent.com/yt-dlp/yt-dlp/master/THIRD_PARTY_LICENSES.txt",
        "Deno.txt": "https://raw.githubusercontent.com/denoland/deno/main/LICENSE.md",
    }.items():
        (LICENCAS / nome).write_bytes(ler(url))
    shutil.copy(Path(sys.base_prefix) / "LICENSE.txt", LICENCAS / "Python.txt")
    (LICENCAS / "LEIA-ME.txt").write_text(
        "O ytb-download inclui estes programas, cada um com a sua licença:\n\n"
        "yt-dlp: https://github.com/yt-dlp/yt-dlp\n"
        "FFmpeg (GPL): https://ffmpeg.org - compilação e código: https://github.com/yt-dlp/FFmpeg-Builds\n"
        "Deno: https://github.com/denoland/deno\n"
        "Python: https://www.python.org\n", encoding="utf-8")

    with zipfile.ZipFile(baixar(INNO)) as z:
        z.extractall(BUILD / "inno")
    subprocess.run([next((BUILD / "inno").rglob("ISCC.exe")), "/Q", RAIZ / "instalador.iss"], check=True)
    print("Pronto:", BUILD / "ytb-download-setup.exe")


if __name__ == "__main__":
    main()
