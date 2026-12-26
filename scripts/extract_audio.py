#!/usr/bin/env python3
"""Extrait la bande son d'une vidéo vers un fichier audio (.wav par défaut).

Le format .wav est idéal pour la transcription avec Whisper.

Exemple :
    python scripts/extract_audio.py mon_film.mkv -o audio_du_film.wav
"""

import argparse
import subprocess
import sys
from pathlib import Path

from ffmpeg_tools import ffmpeg_path


def extract_audio(video_path: Path, audio_path: Path) -> None:
    if video_path.resolve() == audio_path.resolve():
        raise RuntimeError("Le fichier audio de sortie doit différer de la vidéo.")
    # Même fréquence et stéréo que la lecture audio par défaut de MoviePy ;
    # FFmpeg choisit le codec selon l'extension du fichier de sortie.
    result = subprocess.run(
        [
            ffmpeg_path(), "-hide_banner", "-y", "-i", str(video_path),
            "-map", "0:a:0", "-vn", "-ar", "44100", "-ac", "2",
            str(audio_path),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        errors="replace",
    )
    if result.returncode != 0:
        if "matches no streams" in result.stderr:
            raise RuntimeError("Cette vidéo ne contient pas de piste audio.")
        raise RuntimeError(f"Extraction audio impossible :\n{result.stderr[-1000:]}")
    if not audio_path.is_file() or audio_path.stat().st_size == 0:
        raise RuntimeError("Le fichier audio n'a pas été créé.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("video", type=Path, help="Chemin du fichier vidéo")
    parser.add_argument(
        "-o", "--output", type=Path, default=None,
        help="Fichier audio de sortie (défaut : <nom_video>.wav)",
    )
    args = parser.parse_args()

    if not args.video.is_file():
        sys.exit(f"Erreur : fichier introuvable : {args.video}")

    audio_path = args.output or args.video.with_suffix(".wav")

    print(f"Extraction de la piste audio de {args.video.name}...")
    try:
        extract_audio(args.video, audio_path)
    except RuntimeError as e:
        sys.exit(f"Erreur : {e}")
    except Exception as e:
        sys.exit(
            f"Erreur : {e}\n"
            "Assurez-vous que le fichier vidéo est valide et que FFmpeg est installé."
        )

    print(f"Extraction terminée : {audio_path}")


if __name__ == "__main__":
    main()
