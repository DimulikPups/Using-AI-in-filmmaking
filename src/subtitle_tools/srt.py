import os
from pathlib import Path

from src.subtitle_tools.translate import translate


def srt_time(seconds):
    total_ms = round(seconds * 1000)
    hours, remaining_ms = divmod(total_ms, 3_600_000)
    minutes, remaining_ms = divmod(remaining_ms, 60_000)
    seconds, milliseconds = divmod(remaining_ms, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"


def split_sentences(words):
    subtitles = []
    # В этот список собираются слова до первой точки,
    # потом готовая строка уходит в subtitles выше,
    # а этот список очищается (метод save этим занимается)
    curr_words = []

    def save():
        if curr_words:
            subtitles.append({
                "start": curr_words[0]["start"],
                "end": curr_words[-1]["end"],
                "text": " ".join(
                    word["word"].strip() for word in curr_words
                ),
            })

    for word in words:
        if not word["word"].strip():
            continue

        curr_words.append(word)
        if word["word"].strip().rstrip('"\'»”’)]}').endswith(('.', '!', '?', '…')):
            save()
            curr_words = []

    save()
    return subtitles


def build_srt(segments, subtitle_name, output_dir='tests/subtitles'):
    nonempty_segments = [segment for segment in segments if segment['text'].strip()]
    os.makedirs(output_dir, exist_ok=True)
    output_path = Path(output_dir) / f'{subtitle_name}.srt'
    with open(output_path, 'w', encoding='UTF-8') as file:
        for number, segment in enumerate(nonempty_segments, start=1):
            subtitle_text = segment['text']
            start = srt_time(segment['start'])
            end = srt_time(segment['end'])
            file.write(f'{number}\n{start} --> {end}\n{subtitle_text}\n\n')
    return str(output_path)


def build_translation(subtitle_path, target_language):
    # делаем имя нового файла, например video_eng.srt
    p = Path(subtitle_path)
    name = p.stem + "_" + target_language + p.suffix
    new_path = p.with_name(name)

    # получаем перевод
    result = translate(subtitle_path, target_language)
    translated = result["subtitles"]

    # читаем старый файл
    f = open(subtitle_path, "r", encoding="utf-8")
    data = f.read()
    f.close()

    blocks = data.strip().split("\n\n")

    # записываем новый файл
    out = open(new_path, "w", encoding="utf-8")
    i = 0
    for block in blocks:
        lines = block.splitlines()
        # print(lines)
        out.write(lines[0] + "\n")
        out.write(lines[1] + "\n")
        out.write(translated[i]["text"] + "\n\n")
        i = i + 1
    out.close()

    return new_path
