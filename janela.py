"""Janela do ytb-download: links, formato, pasta e botão Baixar."""
import ctypes
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText
from urllib.parse import parse_qs, urlparse

from baixar import PASTA_PADRAO, argumentos

INSTALADO = getattr(sys, "frozen", False)
BIN = Path(sys.executable).parent / "bin"
YT_DLP = [str(BIN / "yt-dlp.exe")] if INSTALADO else [sys.executable, "-m", "yt_dlp"]

# O yt-dlp imprime uma linha por acontecimento: TIPO, tabulação, dados.
SAIDA = [
    "--ignore-config", "--encoding", "utf-8", "--no-warnings", "--newline", "--progress",
    "--print", "before_dl:INICIO\t%(playlist_autonumber|1)d\t%(n_entries|1)d\t%(title)s",
    "--print", "after_move:FIM\t%(title)s",
    "--progress-template", "download:PROGRESSO\t%(progress._percent_str)s",
    "--progress-template", "postprocess:CONVERSAO",
]

ERROS = {
    "private video": "Este vídeo é privado.",
    "confirm your age": "Este vídeo tem restrição de idade e exige login.",
    "members-only": "Este vídeo é exclusivo para membros do canal.",
    "not a bot": "O YouTube bloqueou os downloads por enquanto. Tente de novo mais tarde.",
    "video unavailable": "Este vídeo não está disponível.",
    "video is unavailable": "Este vídeo não está disponível.",
    "playlist does not exist": "Esta playlist não existe ou é privada.",
    "no space left": "Não há espaço livre no disco.",
    "getaddrinfo failed": "Sem conexão com a internet.",
    "permission denied": "Um arquivo está em uso ou a pasta está protegida. Feche o player e tente de novo.",
    "access is denied": "Um arquivo está em uso ou a pasta está protegida. Feche o player e tente de novo.",
}


def separar_links(texto):
    """Devolve (links do YouTube, textos que não são links do YouTube)."""
    links, invalidos = [], []
    for item in texto.split():
        link = item if "://" in item else f"https://{item}"
        try:
            url = urlparse(link)
            host = url.hostname or ""
        except ValueError:
            invalidos.append(item)
            continue
        do_youtube = host in ("youtube.com", "youtu.be") or host.endswith(".youtube.com")
        if do_youtube and url.scheme in ("http", "https") and url.path.strip("/"):
            links.append(link)
        else:
            invalidos.append(item)
    return links, invalidos


def video_dentro_de_playlist(link):
    url = urlparse(link)
    parametros = parse_qs(url.query)
    return "list" in parametros and ("v" in parametros or url.hostname == "youtu.be")


def traduzir_erro(linha):
    for trecho, mensagem in ERROS.items():
        if trecho in linha.lower():
            return mensagem
    return "Não foi possível baixar. Detalhe técnico: " + linha.removeprefix("ERROR:").strip()


class Janela(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ytb-download")
        if INSTALADO:
            self.iconbitmap(sys.executable)
        self.eventos = queue.Queue()
        self.processo = None
        self.baixando = False
        self.cancelado = False
        self.formato = tk.StringVar(value="video")
        self.pasta = tk.StringVar(value=str(PASTA_PADRAO))
        self.estado = tk.StringVar(value="Cole os links e clique em Baixar.")
        self.montar()
        self.protocol("WM_DELETE_WINDOW", self.fechar)

    def montar(self):
        corpo = ttk.Frame(self, padding=16)
        corpo.pack(fill="both", expand=True)
        corpo.columnconfigure(0, weight=1)
        corpo.rowconfigure(1, weight=1)
        corpo.rowconfigure(9, weight=1)

        ttk.Label(corpo, text="1. Cole os links do YouTube, um por linha").grid(sticky="w")
        self.links = ScrolledText(corpo, height=5, width=70, font="TkDefaultFont", undo=True)
        self.links.grid(row=1, columnspan=2, sticky="nsew", pady=4)
        self.links.bind("<Tab>", lambda e: (e.widget.tk_focusNext().focus(), "break")[1])
        self.links.focus()
        ttk.Button(corpo, text="Colar", command=self.colar).grid(row=0, column=1, sticky="e")

        ttk.Label(corpo, text="2. Escolha o formato").grid(row=2, sticky="w", pady=(12, 0))
        formatos = ttk.Frame(corpo)
        formatos.grid(row=3, sticky="w", pady=4)
        for texto, valor in (("Vídeo", "video"), ("Só o áudio (MP3)", "mp3")):
            ttk.Radiobutton(formatos, text=texto, value=valor, variable=self.formato).pack(side="left", padx=(0, 16))

        ttk.Label(corpo, text="3. Escolha onde salvar").grid(row=4, sticky="w", pady=(12, 0))
        ttk.Entry(corpo, textvariable=self.pasta, state="readonly").grid(row=5, sticky="ew", pady=4)
        ttk.Button(corpo, text="Escolher pasta…", command=self.escolher_pasta).grid(row=5, column=1, padx=(8, 0))

        botoes = ttk.Frame(corpo)
        botoes.grid(row=6, columnspan=2, sticky="ew", pady=(16, 8))
        self.botao_baixar = ttk.Button(botoes, text="Baixar", command=self.baixar)
        self.botao_baixar.pack(side="left", ipadx=16, ipady=4)
        self.botao_cancelar = ttk.Button(botoes, text="Cancelar", command=self.cancelar, state="disabled")
        self.botao_cancelar.pack(side="left", padx=8, ipady=4)
        ttk.Button(botoes, text="Abrir pasta", command=self.abrir_pasta).pack(side="right", ipady=4)

        self.barra = ttk.Progressbar(corpo)
        self.barra.grid(row=7, columnspan=2, sticky="ew")
        ttk.Label(corpo, textvariable=self.estado, wraplength=560).grid(row=8, columnspan=2, sticky="w", pady=4)
        self.lista = ScrolledText(corpo, height=8, width=70, font="TkDefaultFont", state="disabled", wrap="word")
        self.lista.grid(row=9, columnspan=2, sticky="nsew")

    def colar(self):
        try:
            self.links.insert("end", self.clipboard_get().strip() + "\n")
        except tk.TclError:  # área de transferência vazia ou sem texto
            pass

    def escolher_pasta(self):
        pasta = filedialog.askdirectory(title="Escolha onde salvar", initialdir=self.pasta.get())
        if pasta:
            self.pasta.set(str(Path(pasta)))

    def abrir_pasta(self):
        if self.criar_pasta():
            os.startfile(self.pasta.get())

    def criar_pasta(self):
        try:
            Path(self.pasta.get()).mkdir(parents=True, exist_ok=True)
            return True
        except OSError:
            messagebox.showerror("Pasta indisponível", "Não foi possível usar esta pasta. Escolha outra.")
            return False

    def anotar(self, texto):
        self.lista["state"] = "normal"
        self.lista.insert("end", texto + "\n")
        self.lista.see("end")
        self.lista["state"] = "disabled"

    def baixar(self):
        links, invalidos = separar_links(self.links.get("1.0", "end"))
        if invalidos:
            messagebox.showwarning("Confira os links", "Isto não é um link do YouTube:\n\n" + "\n".join(invalidos[:5]))
            return
        if not links:
            messagebox.showinfo("Faltam os links", "Cole pelo menos um link do YouTube.")
            return
        opcoes = []
        if any(map(video_dentro_de_playlist, links)):
            resposta = messagebox.askyesnocancel(
                "Baixar a playlist inteira?",
                "Há link de vídeo que faz parte de uma playlist.\n\n"
                "Sim: baixar a playlist inteira.\nNão: baixar só o vídeo.")
            if resposta is None:
                return
            if not resposta:
                opcoes = ["--no-playlist"]
        if not self.criar_pasta():
            return

        self.baixando, self.cancelado = True, False
        self.prontos = self.erros = 0
        self.botao_baixar["state"] = "disabled"
        self.botao_cancelar["state"] = "normal"
        self.lista["state"] = "normal"
        self.lista.delete("1.0", "end")
        self.estado.set("Preparando…")
        self.barra["value"] = 0
        comando = [*YT_DLP, *SAIDA, *opcoes, *argumentos(links, self.formato.get() == "mp3", self.pasta.get())]
        threading.Thread(target=self.executar, args=(comando,), daemon=True).start()
        self.after(100, self.ler_eventos)

    def executar(self, comando):
        """Roda fora da thread da janela; só fala com ela pela fila de eventos."""
        extras = {
            "stdin": subprocess.DEVNULL, "stdout": subprocess.PIPE, "stderr": subprocess.STDOUT,
            "creationflags": subprocess.CREATE_NO_WINDOW,
            # o yt-dlp encontra o FFmpeg e o Deno instalados junto com o programa
            "env": os.environ | {"PATH": f"{BIN}{os.pathsep}{os.environ['PATH']}"},
        }
        try:
            if INSTALADO:
                # o YouTube muda com frequência; sem internet, segue com a versão atual
                self.eventos.put("ATUALIZACAO")
                subprocess.run([*YT_DLP, "--ignore-config", "--update"], **extras)
            if not self.cancelado:
                self.processo = subprocess.Popen(comando, encoding="utf-8", errors="replace", **extras)
                if self.cancelado:  # cancelado enquanto o processo abria
                    self.encerrar_processo()
                for linha in self.processo.stdout:
                    self.eventos.put(linha.rstrip("\n"))
                self.processo.wait()
        except OSError:
            self.eventos.put("ERROR: componente ausente")
        self.processo = None
        self.eventos.put("ACABOU")

    def ler_eventos(self):
        while not self.eventos.empty():
            tipo, *dados = self.eventos.get().split("\t")
            if tipo == "ATUALIZACAO":
                self.estado.set("Procurando atualizações…")
            elif tipo == "INICIO":
                self.barra["value"] = 0
                self.estado.set(f"Baixando {dados[0]} de {dados[1]}: {dados[2]}")
            elif tipo == "PROGRESSO":
                try:
                    self.barra["value"] = float(dados[0].strip().rstrip("%"))
                except ValueError:  # tamanho desconhecido
                    pass
            elif tipo == "CONVERSAO":
                self.barra["value"] = 100
            elif tipo == "FIM":
                self.prontos += 1
                self.anotar(f"✓ {dados[0]}")
            elif tipo == "ERROR: componente ausente":
                self.erros += 1
                self.anotar("✗ Falta um componente do programa. Instale o ytb-download de novo.")
            elif tipo.startswith("ERROR:") and not self.cancelado:
                self.erros += 1
                self.anotar(f"✗ {traduzir_erro(tipo)}")
            elif tipo == "ACABOU":
                self.terminar()
                return
        self.after(100, self.ler_eventos)

    def terminar(self):
        self.baixando = False
        self.botao_baixar["state"] = "normal"
        self.botao_cancelar["state"] = "disabled"
        self.barra["value"] = 0 if self.cancelado else 100
        if self.cancelado:
            self.estado.set(f"Cancelado. Arquivos prontos: {self.prontos}.")
        else:
            self.estado.set(f"Concluído. Arquivos prontos: {self.prontos}. Erros: {self.erros}.")

    def cancelar(self):
        self.cancelado = True
        self.botao_cancelar["state"] = "disabled"
        self.estado.set("Cancelando…")
        self.encerrar_processo()

    def encerrar_processo(self):
        if processo := self.processo:
            # /T encerra também o FFmpeg e os outros processos que o yt-dlp abriu
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(processo.pid)],
                           capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)

    def fechar(self):
        if self.baixando:
            if not messagebox.askyesno("Sair", "Há um download em andamento. Cancelar e sair?"):
                return
            self.cancelar()
        self.destroy()


if __name__ == "__main__":
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # texto nítido em telas com zoom
    if INSTALADO:
        # o PyInstaller altera a busca de DLLs, e os programas abertos por nós herdariam isso
        ctypes.windll.kernel32.SetDllDirectoryW(None)
    Janela().mainloop()
