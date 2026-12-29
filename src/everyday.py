"""Short, dated readings about ordinary objects and household life."""
from readings import Readings


class EverydayLife(Readings):
    path = 'tarix/kundalik-hayot/'
    show_sources = True

    def title(self, lang):
        return self.site.L(lang, 'Kundalik hayot', 'Кундалик ҳаёт', 'Повседневная жизнь', 'Everyday life')

    def intro(self, lang):
        L = lambda *args: self.site.L(lang, *args)
        title = L('Qadimgi Surxon vohasida kundalik hayot', 'Қадимги Сурхон воҳасида кундалик ҳаёт',
                  'Повседневная жизнь древней Сурханской долины', 'Everyday life in ancient Surkhandarya')
        lead = L('Pista pöçoği, ikkita mis tanga, bir dona muhr. Turli davrlardan qolgan şu buyumlar orqali voha aholisining uyiga, ustaxonasiga va bozoriga nazar taşlaymiz.',
                 'Писта пўчоғи, иккита мис танга, бир дона муҳр. Турли даврлардан қолган шу буюмлар орқали воҳа аҳолисининг уйига, устахонасига ва бозорига назар ташлаймиз.',
                 'Скорлупа фисташек, две медные монеты и глиняная печать. Находки разных эпох позволяют заглянуть в дома, мастерские и на рынки долины.',
                 'Pistachio shells, two copper coins and a clay stamp. Finds from different centuries take us into the homes, workshops and markets of the valley.')
        return title, lead
