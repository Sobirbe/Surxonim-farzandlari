"""Local photographic records with per-image attribution and stable album URLs."""
from html import escape


class PhotoHistory:
    path = "tarix/kecha-va-bugun/"

    def __init__(self, site, albums, base):
        self.site = site
        self.albums = albums
        self.assets = base + "/assets/album/"

        # Each album's first selected landscape also represents its district.
        self.previews = {}
        for area, photos in albums.items():
            for photo in photos:
                if 'preview_size' not in photo:
                    continue
                for section in ('hudud/', 'tarix/hudud/', self.path):
                    self.previews.setdefault(section + area + '/', photo)
                if 'site' in photo:
                    self.previews['yodgorliklar/' + photo['site'] + '/'] = photo
        for story in site.stories:
            source = (story.get('photo') or {}).get('source_url')
            match = next((p for p in self.previews.values() if p['source'] == source), None)
            if match:
                self.previews['hikoyalar/' + story['slug'] + '/'] = match
        self.default_preview = self.previews['yodgorliklar/darband-darasi-temir-darvoza/']

    def sharing_tags(self, lang, path, origin):
        photo = self.previews.get(path, self.default_preview)
        url = escape(origin + self.assets + photo['file'])
        width, height = photo['preview_size']
        credit = escape(' · '.join(filter(None, (photo['author'], photo['license']))))
        alt = self.caption(lang, photo) + ' · ' + credit
        return f"""<meta property="og:image" content="{url}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="{width}">
<meta property="og:image:height" content="{height}">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{url}">
<meta name="twitter:image:alt" content="{alt}">"""

    def title(self, lang):
        return self.site.L(lang, 'Surxon keça va bugun', 'Сурхон кеча ва бугун',
                           'Сурхан вчера и сегодня', 'Surkhandarya then and now')

    def url(self, lang, key):
        return self.site.url(lang, self.path + key + '/')

    def link(self, lang, key):
        text = self.site.L(lang, 'Suratlar', 'Суратлар', 'Фотографии', 'Photographs')
        return f'<p class="centre"><a href="{self.url(lang,key)}">{text} · {self.title(lang)} →</a></p>'

    def caption(self, lang, photo):
        if 'caption' in photo:
            return escape(photo['caption'][lang])
        history = self.site.history
        return escape(history.monument_name(history.sites[photo['site']], lang))

    def credit(self, lang, photo):
        L = lambda *args: self.site.L(lang, *args)
        year = photo['year'] or L('Sana noma’lum', 'Сана номаълум', 'Дата неизвестна', 'Date unknown')
        author = escape(photo['author'] or L('Muallif noma’lum', 'Муаллиф номаълум', 'Автор неизвестен', 'Unknown photographer'))
        licence = photo['license']
        source = escape(photo['source'])
        if licence == 'Public domain':
            rights = L('Umumiy mulk', 'Умумий мулк', 'Общественное достояние', 'Public domain')
        else:
            code = 'publicdomain/zero/1.0' if licence == 'CC0' else 'licenses/' + licence[3:].lower().replace(' ', '/')
            rights = f'<a href="https://creativecommons.org/{code}/">{licence}</a>'
        return f'<div class="ph-credit"><b>{year}</b> · {author} / {rights} · <a href="{source}">Wikimedia Commons</a></div>'

    def figure(self, lang, photo):
        caption = self.caption(lang, photo)
        label = caption
        if 'site' in photo:
            href = self.site.url(lang, 'yodgorliklar/' + photo['site'] + '/')
            label = f'<a href="{href}">{caption}</a>'
        img = self.assets + photo['file']
        tag = self.site.img_tag(img, photo, "", caption, (480, 960), "(max-width:760px) 100vw, 600px")
        return f'''<figure><a class="ph-open" href="{img}">{tag}</a>
<figcaption>{label}{self.credit(lang,photo)}</figcaption></figure>'''

    def comparison(self, lang, overview=False):
        L = lambda *args: self.site.L(lang, *args)
        pair = self.albums['jarqorgon'][:2]
        label = L('Suratlarni taqqoslaş', 'Суратларни таққослаш', 'Сравнить снимки', 'Compare photographs')
        question = L('Minora tagidagi maydonça qanday özgargan?', 'Минора тагидаги майдонча қандай ўзгарган?',
                     'Что изменилось у подножия минарета?', 'What changed at the foot of the minaret?')
        note = L('2021 yilgi suratda maydonça oçiq. Beş yil ötib, daraxtlar minora asosini qisman tösib turibdi. Suratlar biroz farqli nuqtalardan olingan.',
                 '2021 йилги суратда майдонча очиқ. Беш йил ўтиб, дарахтлар минора асосини қисман тўсиб турибди. Суратлар бироз фарқли нуқталардан олинган.',
                 'В 2021 году площадка открыта. Пять лет спустя деревья частично закрывают основание минарета. Точки съёмки немного различаются.',
                 'In 2021 the courtyard is open. Five years later, trees partly hide the base of the tower. The camera positions differ slightly.')
        images, credits = [], []
        caption = self.caption(lang,pair[0])
        for p in pair:
            img = self.assets + p['file']
            tag = self.site.img_tag(img, p, "", f'{caption}, {p["year"]}', (480, 960), "(max-width:760px) 50vw, 500px")
            images.append(f'<div>{tag}<b>{p["year"]}</b></div>')
            credits.append(f'<div><a href="{img}" aria-label="{caption}, {p["year"]}">{caption}</a>{self.credit(lang,p)}</div>')
        route = self.url(lang,'jarqorgon') if overview else self.site.url(lang, 'yodgorliklar/jarqorgon-minorasi/')
        return f'''<div class="ph-pair"><a href="{route}">{caption}</a><h2>{question}</h2><p>{note}</p>
<div class="ph-views">{''.join(images)}</div>
<label hidden>{label} <input type="range" value="50" min="0" max="100"></label>
<div class="ph-grid">{''.join(credits)}</div></div>'''

    def note(self, lang, key):
        L = lambda *args: self.site.L(lang, *args)
        if key == 'denov':
            return L('Eski suratda qal’a devorlari yaqqol körinadi. 2009 yilgi suratda oldingi örinni bozor rastalari egallagan. Wikimedia Commons birinçi suratni 1907–1908 yillarga oid deb körsatadi. Bu sana arxiv manbasida tasdiqlanmagan.',
                     'Эски суратда қалъа деворлари яққол кўринади. 2009 йилги суратда олдинги ўринни бозор расталари эгаллаган. Wikimedia Commons биринчи суратни 1907–1908 йилларга оид деб кўрсатади. Бу сана архив манбасида тасдиқланмаган.',
                     'На раннем снимке хорошо видны стены крепости. В 2009 году на переднем плане торговые ряды. Wikimedia Commons датирует первый снимок 1907–1908 годами. Архивного подтверждения этой даты у нас нет.',
                     'The fortress walls stand out in the early photograph. In 2009, market stalls fill the foreground. Wikimedia Commons dates the first view to 1907–1908. We could not confirm that date in an archive.')
        if key in ('termiz-tumani', 'termiz-shahri'):
            chapter = next(c for c in self.site.history.chapters if c['slug'] == 'hayraton')
            return L('1988 yil mayida Termizda askarlarni kutib olişdi. Oradan töqqiz oy ötib, 1989 yil 15 fevralda sönggi sovet kolonnasi Döstlik köprigidan ötdi.',
                     '1988 йил майида Термизда аскарларни кутиб олишди. Орадан тўққиз ой ўтиб, 1989 йил 15 февралда сўнгги совет колоннаси Дўстлик кўпригидан ўтди.',
                     'В мае 1988 года в Термезе встречали солдат. Девять месяцев спустя, 15 февраля 1989 года, по мосту Дружбы прошла последняя советская колонна.',
                     'In May 1988, people in Termez welcomed soldiers home. Nine months later, on 15 February 1989, the last Soviet column crossed the Friendship Bridge.') + ' ' + self.site.history.link(lang,chapter,after=' →')
        return ''

    def build(self, lang):
        site = self.site
        L = lambda *args: site.L(lang, *args)
        title = self.title(lang)
        index = site.url(lang,self.path)
        places = L('Hududni tanlang', 'Ҳудудни танланг', 'Выберите район или город', 'Choose a district or city')
        lead = L('Suratlardagi sanalar surat olingan vaqtni bildiradi. Ayrim topilmalar hozir boşqa joydagi muzeylarda saqlanadi.',
                 'Суратлардаги саналар сурат олинган вақтни билдиради. Айрим топилмалар ҳозир бошқа жойдаги музейларда сақланади.',
                 'Даты относятся ко времени съёмки. Некоторые находки из этих районов сегодня хранятся в музеях за их пределами.',
                 'Dates refer to the photographs. Some objects found in these districts are now in museums elsewhere.')
        cards, credits = [], []
        sources = L('Muqova suratlarining manbalari', 'Муқова суратларининг манбалари',
                    'Источники фотографий на обложках', 'Cover photo credits')
        contribute = L('Eski suratlaringiz bormi? Ulaşiş uçun bizga yozing.',
                       'Эски суратларингиз борми? Улашиш учун бизга ёзинг.',
                       'Есть старые фотографии? Поделитесь ими с нами.',
                       'Have an old photograph of this place? Share it with us.')
        for key, photos in self.albums.items():
            name = escape(site.tmap[key]['name'][lang])
            count = len(photos)
            cover = self.assets + photos[0]['file']
            credits.append(f'<div>{name}{self.credit(lang,photos[0])}</div>')
            tag = self.site.img_tag(cover, photos[0], "", "", (320, 640), "(max-width:760px) 50vw, 400px")
            cards.append(f'''<a href="{self.url(lang,key)}">{tag}
<span>{name} <b>{count}</b></span></a>''')
            note = self.note(lang,key)
            reading = site.history.places[key]
            context = escape(reading['lead'][lang]) + ' ' + escape(reading['body'][lang].splitlines()[0])
            feature = self.comparison(lang) if key == 'jarqorgon' else ''
            figures = ''.join(self.figure(lang,p) for p in (photos[2:] if feature else photos))
            album = f'''<div class="ph-history"><a href="{index}#albums">← {title}</a>
<h1>{name}</h1>{f'<p>{note}</p>' if note else ''}{feature}
<div class="ph-grid">{figures}</div>
<h2>{escape(reading["title"][lang])}</h2>
<p>{context}<br><a href="{site.history.local_url(lang,key)}">{site.history.local_title(lang)} →</a></p>
<p><a href="{site.url(lang,'hissa/')}">{contribute}</a></p>
<a href="{index}#albums">← {places}</a></div>'''
            site.page(lang, self.path + key + '/', name + ' · ' + title, album)
        total = sum(map(len, self.albums.values()))
        summary = L(f'14 tuman va Termiz şahri · {total} ta surat', f'14 туман ва Термиз шаҳри · {total} та сурат',
                    f'14 районов и город Термез · {total} фото', f'14 districts and Termez city · {total} photographs')
        intro = f'''<div class="ph-history"><a href="{site.url(lang,'tarix/')}">← {site.history.title(lang)}</a>
<h1>{title}</h1><p>{summary} · <a href="#albums">{places} ↓</a></p>
{self.comparison(lang, overview=True)}
<h2 id="albums">{places}</h2><p>{lead}</p><nav class="ph-cards" aria-label="{places}">{''.join(cards)}</nav>
<details><summary>{sources}</summary><div class="ph-grid">{''.join(credits)}</div></details></div>'''
        site.page(lang, self.path, title, intro, description=summary)
