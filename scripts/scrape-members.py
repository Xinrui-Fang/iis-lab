#!/usr/bin/env python3
"""Scrape https://iis-lab.org/members/ into src/data/markdown/Members.md"""
from __future__ import annotations

import html as h
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'src/data/markdown/Members.md'
PAGE_URL = 'https://iis-lab.org/members/'

HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
        'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    ),
    'Referer': 'https://iis-lab.org/',
}

INTERNAL = {
    'https://iis-lab.org/member/koji-yatani/': '/member/koji-yatani',
    'https://iis-lab.org/member/koji-yatani': '/member/koji-yatani',
}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode('utf-8', errors='replace')


def strip_tags(s: str) -> str:
    s = re.sub(r'<br\s*/?>', '\n', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    return h.unescape(s).strip()


def cell_text(td: str) -> tuple[str, str]:
    td = re.sub(r'<br\s*/?>', '<br>', td, flags=re.I)
    match = re.search(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', td, re.S | re.I)
    url = ''
    if match:
        url = h.unescape(match.group(1).strip())
        url = INTERNAL.get(url, url)
    text = re.sub(r'<a[^>]*>|</a>', '', td, flags=re.I)
    text = re.sub(r'<(?!br\b)[^>]+>', '', text, flags=re.I)
    text = h.unescape(text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\s*<br>\s*', '<br>', text).strip()
    return text, url


def esc_cell(value: str) -> str:
    return value.replace('|', '\\|')


def parse_intro(html: str) -> tuple[str, str]:
    intro_match = re.search(r'<div class="entry-content[^"]*">(.*?)<table', html, re.S)
    intro_ja = ''
    intro_en = ''
    if not intro_match:
        return intro_ja, intro_en
    for paragraph in re.findall(r'<p[^>]*>(.*?)</p>', intro_match.group(1), re.S | re.I):
        text = strip_tags(paragraph)
        if not text or text == '\xa0':
            continue
        for line in [ln.strip() for ln in text.split('\n') if ln.strip()]:
            if re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', line):
                intro_ja = line
            else:
                intro_en = line
    return intro_ja, intro_en


def parse_sections(html: str) -> list[dict]:
    table_match = re.search(
        r'<table[^>]*id="tablepress-1"[^>]*>(.*?)</table>',
        html,
        re.S | re.I,
    )
    if not table_match:
        raise SystemExit('Members table not found')

    sections: list[dict] = []
    current: dict | None = None
    for row_html in re.findall(r'<tr[^>]*>(.*?)</tr>', table_match.group(1), re.S | re.I):
        cells = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', row_html, re.S | re.I)
        if not cells:
            continue

        joined = ''.join(cells)
        if ('colspan' in row_html or len(cells) == 1) and '<strong>' in joined:
            title_match = re.search(r'<strong>(.*?)</strong>', joined, re.S | re.I)
            if not title_match:
                continue
            current = {'title': strip_tags(title_match.group(1)), 'rows': []}
            sections.append(current)
            continue

        texts = [strip_tags(cell) for cell in cells]
        if texts and texts[0].upper() == 'NAME':
            continue
        if len(cells) < 3 or current is None:
            continue

        name_en, url_en = cell_text(cells[0])
        name_ja, url_ja = cell_text(cells[1])
        affiliation, _ = cell_text(cells[2])
        if not name_en and not name_ja and not affiliation:
            continue
        current['rows'].append(
            {
                'nameEn': name_en or name_ja or '(unnamed)',
                'nameJa': name_ja if name_en else '',
                'url': url_en or url_ja,
                'affiliation': affiliation,
            }
        )
    return sections


def main() -> None:
    html = fetch(PAGE_URL)
    intro_ja, intro_en = parse_intro(html)
    sections = parse_sections(html)

    lines = [
        '---',
        'intro_ja: |',
        intro_ja,
        'intro_en: |',
        intro_en,
        '---',
        '',
    ]
    for section in sections:
        lines.append(f"## {section['title']}")
        lines.append('')
        lines.append('| nameEn | nameJa | url | affiliation |')
        lines.append('| --- | --- | --- | --- |')
        for row in section['rows']:
            lines.append(
                '| '
                + ' | '.join(
                    [
                        esc_cell(row['nameEn']),
                        esc_cell(row['nameJa']),
                        esc_cell(row['url']),
                        esc_cell(row['affiliation']),
                    ]
                )
                + ' |'
            )
        lines.append('')

    OUT.write_text('\n'.join(lines).rstrip() + '\n')
    total = sum(len(section['rows']) for section in sections)
    print(f'Wrote {len(sections)} sections, {total} rows to {OUT}')


if __name__ == '__main__':
    main()
