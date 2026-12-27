"""Testes sem internet. Rodar: py -m unittest"""
import sys
import unittest
from pathlib import Path

from baixar import argumentos
from janela import separar_links, traduzir_erro, video_dentro_de_playlist

sys.path.insert(0, str(Path(__file__).parent / "plugins" / "titulo"))
from yt_dlp_plugins.postprocessor.titulo import titulo_sem_artista


class Testes(unittest.TestCase):
    def test_links(self):
        bons = ["https://www.youtube.com/watch?v=a", "https://youtu.be/a", "https://music.youtube.com/watch?v=a"]
        self.assertEqual(separar_links("\n".join(bons)), (bons, []))
        self.assertEqual(separar_links("youtube.com/watch?v=a"), (["https://youtube.com/watch?v=a"], []))
        ruins = ["--exec", "https://vimeo.com/1", "https://youtube.com.golpe.com/a", "https://youtube.com/",
                 "file://youtube.com/a", "http://[a"]
        self.assertEqual(separar_links(" ".join(ruins)), ([], ruins))

    def test_video_dentro_de_playlist(self):
        self.assertTrue(video_dentro_de_playlist("https://www.youtube.com/watch?v=a&list=b"))
        self.assertTrue(video_dentro_de_playlist("https://youtu.be/a?list=b"))
        self.assertFalse(video_dentro_de_playlist("https://www.youtube.com/playlist?list=b"))
        self.assertFalse(video_dentro_de_playlist("https://www.youtube.com/watch?v=a"))

    def test_erros(self):
        self.assertEqual(traduzir_erro("ERROR: [youtube] a: Private video. Sign in"), "Este vídeo é privado.")
        self.assertIn("coisa nova", traduzir_erro("ERROR: coisa nova"))

    def test_video_e_mp3_nao_usam_o_mesmo_nome(self):
        """A conversão para MP3 apaga o arquivo de origem; com nomes iguais, apagaria um vídeo."""
        def nome(mp3):
            opcoes = argumentos(["x"], mp3, "p")
            return opcoes[opcoes.index("--output") + 1]
        self.assertNotEqual(nome(True), nome(False))

    def test_titulo(self):
        self.assertEqual(titulo_sem_artista("Ana e Bia - SOL - Ana & Bia", "Ana & Bia"), "SOL")
        self.assertEqual(titulo_sem_artista("Ana & Bia", "Ana & Bia"), "Ana & Bia")
        self.assertEqual(titulo_sem_artista("Sol - Ao Vivo", ""), "Sol - Ao Vivo")


if __name__ == "__main__":
    unittest.main()
