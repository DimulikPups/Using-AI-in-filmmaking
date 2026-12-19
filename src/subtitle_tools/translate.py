import json

import requests

from src.config import get_routerai_api_key, get_translation_model


def parse_translations(api_response):
    # достаём из ответа сервера нужный кусок
    msg = api_response['choices'][0]['message']['content']
    res = json.loads(msg)
    return res['subtitles']


def translate(subtitle_path, target_language):
    subtitle_entries = []

    # читаем файл с субтитрами
    f = open(subtitle_path, "r", encoding="utf-8")
    data = f.read()
    f.close()

    blocks = data.strip().split("\n\n")

    for block in blocks:
        lines = block.strip().splitlines()
        # print(lines)

        # в блоке 1 строка это номер, 2 это время, дальше текст
        t = ""
        for j in range(2, len(lines)):
            t = t + lines[j].strip() + " "
        t = t.strip()

        if t != "":
            subtitle_entries.append({"id": int(lines[0]), "text": t})

    url = "https://routerai.ru/api/v1/chat/completions"
    headers = {
        "Authorization": "Bearer " + get_routerai_api_key(),
        "Content-Type": "application/json"
    }

    translation_result = {"subtitles": []}

    i = 0
    while i < len(subtitle_entries):
        subtitle_batch = subtitle_entries[i:i + 50]
        print("отправляю", i, "-", i + 50)

        data = {
            "model": get_translation_model(),
            "messages": [
                {
                    "role": "system",
                    "content": "Переведи субтитры на " + target_language + " язык. Учитывай контекст соседних реплик. Сохрани все id и количество элементов. Не объединяй и не пропускай реплики. Переводи только значения text. Верни JSON-объект вида {\"subtitles\": [{\"id\": 1, \"text\": \"Перевод\"}]}. Не добавляй пояснений."
                },
                {
                    "role": "user",
                    "content": json.dumps(subtitle_batch, ensure_ascii=False)
                }
            ],
            "response_format": {"type": "json_object"}
        }
        response = requests.post(url, headers=headers, json=data, timeout=120)
        response.raise_for_status()
        translated_strings = parse_translations(response.json())

        # добавляем переводы в общий список
        for item in translated_strings:
            translation_result["subtitles"].append(item)

        i = i + 50

    return translation_result
