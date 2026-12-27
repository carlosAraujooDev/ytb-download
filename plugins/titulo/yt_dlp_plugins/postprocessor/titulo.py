"""Plugin do yt-dlp: tira o nome do artista do título gravado no MP3."""
from yt_dlp.postprocessor.common import PostProcessor


def titulo_sem_artista(titulo, artista):
    """Tira o artista do título: "Ana e Bia - SOL - Ana & Bia" vira "SOL"."""
    def igual(texto):
        return texto.casefold().replace("&", "e").strip()

    partes = [p for p in titulo.split(" - ") if igual(p) != igual(artista)]
    return " - ".join(partes) or titulo


class TituloSemArtistaPP(PostProcessor):
    def run(self, info):
        # quando o YouTube informa a música ("track"), o yt-dlp já usa esse nome
        if not info.get("track"):
            info["meta_title"] = titulo_sem_artista(info["title"], info.get("uploader") or "")
        return [], info
