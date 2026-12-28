"""A short collection of travel accounts linked to the regional history."""
from readings import Readings


class Travellers(Readings):
    path = 'tarix/sayyohlar/'

    def title(self, lang):
        return self.site.L(lang, 'Sayyohlar nigohida', 'Сайёҳлар нигоҳида',
                           'Глазами путешественников', 'Through travellers’ eyes')

    def intro(self, lang):
        site = self.site
        L = lambda *args: site.L(lang, *args)
        title = L('Surxon vohasi sayyohlar nigohida', 'Сурхон воҳаси сайёҳлар нигоҳида',
                  'Сурхан глазами путешественников', 'Surkhandarya through travellers’ eyes')
        lead = L('Darbandda qönğiroqlar, Termizda bir römol. Tört sayyohning yöl xotiralaridan beş lavha.',
                 'Дарбандда қўнғироқлар, Термизда бир рўмол. Тўрт сайёҳнинг йўл хотираларидан беш лавҳа.',
                 'Колокольчики в Дарбанде, платок в Термезе. Пять историй из путевых записей четырёх путешественников.',
                 'Bells at Darband, a scarf in Termez. Five stories retold from the accounts of four travellers.')
        return title, lead
