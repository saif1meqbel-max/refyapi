#!/usr/bin/env python3
"""Adds SEO tags (description, canonical, Open Graph, Twitter card, per-language
title/description data) to each page, and writes sitemap.xml and robots.txt.
Safe to re-run: it replaces its own block between the seo markers."""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = 'https://saif1meqbel-max.github.io/refyapi/'   # change when a custom domain is added
OG_IMAGE = BASE + 'assets/og-image.jpg'
START, END = '<!-- seo:start -->', '<!-- seo:end -->'

PAGES = {
  'index.html': {
    'title': {'tr': 'REF YAPI — İnşaat ve Yapı', 'en': 'REF YAPI — Construction and Building', 'ru': 'REF YAPI — Строительство'},
    'desc': {
      'tr': '2012\'den bu yana konut, ticari ve endüstriyel yapılarda anahtar teslim inşaat. İstanbul ve Taşkent ofisleri, 500\'den fazla tamamlanan proje.',
      'en': 'Turnkey construction for residential, commercial and industrial buildings since 2012. Offices in Istanbul and Tashkent, 500+ completed projects.',
      'ru': 'Строительство «под ключ» с 2012 года: жильё, коммерция, промышленность. Офисы в Стамбуле и Ташкенте, более 500 завершённых проектов.'}},
  'hakkimizda.html': {
    'title': {'tr': 'Hakkımızda — REF YAPI', 'en': 'About Us — REF YAPI', 'ru': 'О компании — REF YAPI'},
    'desc': {
      'tr': 'REF YAPI 2012\'de Türkiye\'de kuruldu. Hikâyemiz, çalışma standartlarımız ve İstanbul ile Taşkent ofislerimiz.',
      'en': 'REF YAPI was founded in Turkey in 2012. Our story, our working standards and our offices in Istanbul and Tashkent.',
      'ru': 'REF YAPI основана в Турции в 2012 году. Наша история, стандарты работы и офисы в Стамбуле и Ташкенте.'}},
  'references.html': {
    'title': {'tr': 'Referanslarımız — REF YAPI', 'en': 'Our References — REF YAPI', 'ru': 'Наши проекты — REF YAPI'},
    'desc': {
      'tr': 'Otellerden banka merkezlerine, hastanelerden fabrikalara REF YAPI\'nın tamamladığı seçili projeler.',
      'en': 'Selected projects completed by REF YAPI, from hotels and bank headquarters to hospitals and factories.',
      'ru': 'Избранные проекты REF YAPI: от отелей и штаб-квартир банков до больниц и заводов.'}},
  'documents.html': {
    'title': {'tr': 'Belgeler — REF YAPI', 'en': 'Documents — REF YAPI', 'ru': 'Документы — REF YAPI'},
    'desc': {
      'tr': 'REF YAPI sertifikaları, yetki belgeleri ve referans mektupları ile şirket kataloğu.',
      'en': 'REF YAPI certificates, authorisation documents and reference letters, plus the company catalogue.',
      'ru': 'Сертификаты, разрешительные документы и рекомендательные письма REF YAPI, а также каталог компании.'}},
  'istanbul.html': {
    'title': {'tr': 'İstanbul Ofisi — REF YAPI', 'en': 'Istanbul Office — REF YAPI', 'ru': 'Офис в Стамбуле — REF YAPI'},
    'desc': {
      'tr': 'REF YAPI merkez ofisi, Maltepe İstanbul. Adres, telefon ve e-posta bilgileri.',
      'en': 'REF YAPI headquarters in Maltepe, Istanbul. Address, phone and email details.',
      'ru': 'Главный офис REF YAPI в Мальтепе, Стамбул. Адрес, телефон и электронная почта.'}},
  'middle-east-asia.html': {
    'title': {'tr': 'Orta Doğu ve Asya Ofisi — REF YAPI', 'en': 'Middle East & Asia Office — REF YAPI', 'ru': 'Офис: Ближний Восток и Азия — REF YAPI'},
    'desc': {
      'tr': 'REF YAPI Taşkent ofisi: Orta Asya ve çevresindeki projeler için iletişim bilgileri.',
      'en': 'REF YAPI Tashkent office: contact details for projects in Central Asia and the surrounding region.',
      'ru': 'Офис REF YAPI в Ташкенте: контакты для проектов в Центральной Азии и соседних регионах.'}},
  'privacy-policy.html': {
    'title': {'tr': 'Gizlilik Politikası — REF YAPI', 'en': 'Privacy Policy — REF YAPI', 'ru': 'Политика конфиденциальности — REF YAPI'},
    'desc': {
      'tr': 'REF YAPI kişisel verilerin nasıl toplandığını, kullanıldığını ve korunduğunu açıklayan gizlilik politikası.',
      'en': 'REF YAPI privacy policy: how personal data is collected, used and protected.',
      'ru': 'Политика конфиденциальности REF YAPI: как собираются, используются и защищаются персональные данные.'}},
  'cookie-policy.html': {
    'title': {'tr': 'Çerez Politikası — REF YAPI', 'en': 'Cookie Policy — REF YAPI', 'ru': 'Политика cookie — REF YAPI'},
    'desc': {
      'tr': 'REF YAPI web sitesinde kullanılan çerezler ve tercihlerinizi nasıl yönetebileceğiniz.',
      'en': 'Which cookies the REF YAPI website uses and how you can manage your choices.',
      'ru': 'Какие файлы cookie использует сайт REF YAPI и как управлять своими настройками.'}},
  'project.html': {
    'title': {'tr': 'Proje — REF YAPI', 'en': 'Project — REF YAPI', 'ru': 'Проект — REF YAPI'},
    'desc': {'tr': 'REF YAPI proje referansı.', 'en': 'REF YAPI project reference.', 'ru': 'Проект REF YAPI.'},
    'dynamic': True},   # project-render.js sets title and description itself
}

ORG = {
  "@context": "https://schema.org", "@type": "Organization",
  "name": "REF YAPI", "url": BASE, "logo": BASE + "assets/logo-mark.png",
  "foundingDate": "2012", "email": "info@refyapi.com",
  "address": {"@type": "PostalAddress", "streetAddress": "Gülsuyu Mah. Lefke Sk. Tuğcu Plaza No:16/17, Maltepe",
              "addressLocality": "İstanbul", "addressCountry": "TR"}}

def esc(s): return s.replace('&', '&amp;').replace('"', '&quot;')

def block(name, d):
    url = BASE + ('' if name == 'index.html' else name)
    out = [START]
    if not d.get('dynamic'):
        out.append(f'<meta name="description" content="{esc(d["desc"]["tr"])}" />')
        out.append(f'<link rel="canonical" href="{url}" />')
    out += [
        '<meta property="og:type" content="website" />',
        '<meta property="og:site_name" content="REF YAPI" />',
        f'<meta property="og:title" content="{esc(d["title"]["tr"])}" />',
        f'<meta property="og:description" content="{esc(d["desc"]["tr"])}" />',
        f'<meta property="og:image" content="{OG_IMAGE}" />',
        '<meta property="og:image:width" content="1200" />',
        '<meta property="og:image:height" content="630" />',
        '<meta name="twitter:card" content="summary_large_image" />',
    ]
    if not d.get('dynamic'):
        out.append(f'<meta property="og:url" content="{url}" />')
        data = {'title': d['title'], 'desc': d['desc']}
        out.append('<script type="application/json" id="seo-i18n">' + json.dumps(data, ensure_ascii=False) + '</script>')
    if name == 'index.html':
        out.append('<script type="application/ld+json">' + json.dumps(ORG, ensure_ascii=False) + '</script>')
    out.append(END)
    return '\n  '.join(out)

for name, d in PAGES.items():
    p = ROOT / name
    s = p.read_text(encoding='utf-8')
    s = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?  ?', '', s, flags=re.S)
    if not d.get('dynamic'):   # drop any hand-written description, ours replaces it
        s = re.sub(r'[ \t]*<meta name="description" content="[^"]*" />\n', '', s)
    s = s.replace('  <link rel="stylesheet" href="assets/site.css', '  ' + block(name, d) + '\n  <link rel="stylesheet" href="assets/site.css', 1)
    p.write_text(s, encoding='utf-8')

# sitemap: pages plus every project in project-data.js
ids = re.findall(r'"id":\s*"([^"]+)"', (ROOT / 'assets/project-data.js').read_text(encoding='utf-8'))
urls = [BASE + ('' if n == 'index.html' else n) for n in PAGES if n != 'project.html']
urls += [f'{BASE}project.html?id={i}' for i in ids]
(ROOT / 'sitemap.xml').write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n', encoding='utf-8')
(ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n', encoding='utf-8')
print('pages', len(PAGES), 'project urls', len(ids))
