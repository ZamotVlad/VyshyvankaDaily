"""Українські слова в англійському тексті: позначка lang="uk" для екранних читачів."""

import re

_SKIP = re.compile(r"(<(script|style|svg)\b.*?</\2>|<[^>]+>)", re.S | re.I)
_L = "А-Яа-яІіЇїЄєҐґ"
# Фраза починається й закінчується літерою; всередині - пробіли, цифри й розділові знаки
_PHRASE = re.compile(
    rf"[{_L}](?:(?:[{_L}0-9\s'’`.,:;№/()«»\"-]|&(?:\#x27|\#39|quot|laquo|raquo|nbsp);)*[{_L}])?"
)


def mark_ukrainian(html):
    out = []
    for i, part in enumerate(_SKIP.split(html or "")):
        if i % 3 == 2:  # назва пропущеного тега, вже є в самому тегу
            continue
        if i % 3 == 0:
            part = _PHRASE.sub(lambda m: f'<span lang="uk">{m[0]}</span>', part)
        out.append(part)
    return "".join(out)
