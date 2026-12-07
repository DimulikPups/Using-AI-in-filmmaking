import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import imageio_ffmpeg


def get_audio(video_file_path, audio_file_path):
    if os.path.exists(audio_file_path):
        print(
            f"Mp3 файл {os.path.basename(audio_file_path)} уже существует и будет использоваться"
        )
    else:
        command = [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-y",
            "-loglevel",
            "quiet",
            "-i",
            video_file_path,
            "-af",
            "afftdn",
            "-af",
            "loudnorm",
            "-vn",
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            audio_file_path,
        ]
        print("Извлечение mp3 дорожки при помощи ffmpeg..")
        subprocess.run(
            command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True
        )
        print("Мp3 дорожка извлечена..")


def insert_subtitles(video_path, subtitles_path, black_background=False, font_size=16):
    video_path = Path(video_path).resolve()
    subtitles_path = Path(subtitles_path).resolve()

    if not video_path.exists():
        raise FileNotFoundError("Видео не найдено")

    if not subtitles_path.exists():
        raise FileNotFoundError("Файл субтитров не найден")

    suffix = "w_s"
    if black_background:
        suffix = "w_b_s"

    output_path = video_path.with_name(
        video_path.stem + "_" + subtitles_path.stem + "_" + suffix + ".mp4"
    )

    with tempfile.TemporaryDirectory() as temp_dir:
        shutil.copyfile(subtitles_path, Path(temp_dir) / "subtitles.srt")

        style = "FontSize=" + str(int(font_size))

        if black_background:
            style += ",BorderStyle=4,BackColour=&H00000000,Outline=1"

        subtitle_filter = "subtitles=subtitles.srt:force_style='" + style + "'"

        command = [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-y",
            "-i",
            str(video_path),
            "-map",
            "0:v:0",
            "-map",
            "0:a?",
            "-vf",
            subtitle_filter,
            "-c:v",
            "libx264",
            "-crf",
            "18",
            "-preset",
            "medium",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            str(output_path),
        ]

        subprocess.run(command, cwd=temp_dir, check=True)

    return str(output_path)
