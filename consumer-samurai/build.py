#!/usr/bin/env python3
"""web/ 와 data/ 를 한 파일 index.html 로 묶는다. --private 는 밖에 올리면 안 되는 자료(private/)까지 넣은 개인용 파일을 따로 만든다."""
import base64, json, pathlib, sys

R = pathlib.Path(__file__).resolve().parent
rd = lambda p: (R / p).read_text(encoding='utf-8')
D = {'fin': json.loads(rd('data/fin.json')), 'exp': json.loads(rd('data/jp_exports.json')), 'ctry': json.loads(rd('data/jp_countries.json')),
     'us': json.loads(rd('data/us_imports.json')), 'fx': json.loads(rd('data/fx.json')), 'trend': json.loads(rd('data/trends.json')),
     'box': json.loads(rd('data/casio_box.json'))}
priv = '--private' in sys.argv
if priv:
    D['ship'] = json.loads(rd('private/ship.json'))
icon = 'data:image/png;base64,' + base64.b64encode((R / 'samurai-icon.png').read_bytes()).decode()
html = f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Consumer Samurai · 컨슈머 사무라이</title>
<meta name="claude:search" content="일본 시계 3사(세이코·시티즌·카시오) 실적과 시계부문을 한 차트에서 비교하고, 일본 시계 수출, 미국 시계 수입, 지샥 판매량, 검색량, 엔·달러 환율을 시계열로 보는 어두운 배경의 차트 페이지. 엑셀로 복사할 수 있는 표가 있다."><link rel="icon" href="{icon}">
<meta name="description" content="세이코·시티즌·카시오 실적과 시계부문, 일본 시계 수출, 미국 시계 수입, 지샥 판매량, 구글 검색량">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=42dot+Sans:wght@500;700;800&display=swap" rel="stylesheet">
<style>
{rd('web/style.css')}</style></head><body><div class="wrap">
<div class="brand"><img src="{icon}" alt=""><h1>Consumer Samurai<b>.</b></h1><a class="home" href="https://shogun-cb.github.io/">쇼군</a></div>
<nav id="nav"></nav><main id="main"></main></div>
<script>
const D={json.dumps(D, ensure_ascii=False, separators=(',', ':'))};
{rd('web/engine.js')}{rd('web/page.js')}</script></body></html>
'''
out = R / ('private/index.html' if priv else 'index.html')
out.write_text(html, encoding='utf-8')
print(out, len(html) // 1024, 'KB')
