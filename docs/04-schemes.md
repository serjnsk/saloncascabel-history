[← На главную](../README.md)

# 04 · Схемы и домены

Вокруг змеи за 4 года выстроили целую сеть доменов. Сначала другие сайты клеили к ней, чтобы передать вес. После падения пробовали обратное: выносить контент змеи на копии, поддомены и новые домены.

## Карта доменов

```mermaid
flowchart LR
    classDef main fill:#cfe2f9,stroke:#257de0,stroke-width:2px,color:#191919
    classDef glue fill:#c4efe5,stroke:#00b894,color:#191919
    classDef exp fill:#ddd6fa,stroke:#6a4ce2,color:#191919
    classDef dead fill:#f3f3f3,stroke:#c2c2c2,color:#666666

    discordea["discordea.net<br/>2-й испанский дроп"]:::glue
    drops["siemcalsa.com<br/>spainfrankfurt2022.com<br/>nonsmokingchallenge.com<br/>mateoybernabe.com"]:::glue
    canarias["diocesisdecanarias.net<br/>«Канары»"]:::glue
    ganador["casinoganador.es<br/>EMD-прокладка"]:::glue
    eljunco["eljunco.com"]:::glue
    gana["ganaencasino.es<br/>EMD-прокладка"]:::glue

    SC(("saloncascabel.com<br/>«Змея»")):::main
    CT["casinoteca.es<br/>новый домен"]:::main

    subc["casino.saloncascabel.com"]:::exp
    eu["saloncascabel.eu.com"]:::exp
    subs["7 поддоменов<br/>*.saloncascabel.com"]:::exp
    co["SLD на co.com"]:::exp

    discordea -->|"301 постранично<br/>03–10.2023"| SC
    drops -->|"подклейка, merge-страницы<br/>2024"| SC
    canarias -->|"301"| ganador -->|"301 постранично<br/>03–12.2025"| SC
    eljunco -->|"301"| gana -->|"301<br/>с 03.2025"| SC
    SC -->|"301 «раз в раз»<br/>с 31.08.2026"| CT
    SC -.->|"копия, canonical<br/>12.2025"| subc
    SC -.->|"копия, canonical<br/>01–03.2026"| eu
    SC -.->|"статьи на главных<br/>02–05.2026"| subs
    SC -.->|"главная коммерческая<br/>05.2026"| co
```

Зелёные — подклейки к змее, фиолетовые — эксперименты после падения, синие — основной и новый домен.

## Подклейки к змее

| Донор | Схема | Период | Результат |
|---|---|---|---|
| **discordea.net** | постраничные 301 по таблице. Главную донора вели во внутреннюю статью про гемблинг-бота в Discord, а не на главную змеи, чтобы не портить поведенческие | 23.03.2023 – 16.10.2023 | Отклеили во время осенних вылетов 2023 года, повторно отклеивали в 12.2024. Задача #12127385 |
| **Испанские дропы** siemcalsa.com, spainfrankfurt2022.com, nonsmokingchallenge.com, mateoybernabe.com | подклейка; для spainfrankfurt2022 — merge-страница `/cooperacion/spainfrankfurt2022com/` на 7 статей | с 01.2024 | В 12.2024 решили незашедшие дропы не клеить, а пустить «все под ПБН» (#18500314) |
| **Канары** (diocesisdecanarias.net) | 301 на EMD casinoganador.es, оттуда постраничные 301 на змею; 7 статей перенесены один в один | 03.2025 – 26.12.2025 | 22.07.2025 на Канары нашли 192 спамные ссылки с веблистов (48 с анкором saloncascabel). Отклеены 26.12.2025 (#21329511) |
| **eljunco.com** | 301 на EMD ganaencasino.es, оттуда на змею | с 03.2025 | «eljunco — 0, но там всё по ссылкам змеи» |

## Страховка: EMD-заглушки

15.03.2025 на случай падения змеи запустили три заглушки:

- casinos-online-seguros.es (CRAB 2756)
- casinos-online-fiables.es (CRAB 2757)
- casinos-online-espana.org (CRAB 2758)

В июле 2025 года их рассматривали как кандидатов для переезда, но витальные запросы у них проседали.

## Эксперименты после падения

| Схема | Что сделали | Период | Что показал CRAB |
|---|---|---|---|
| **Папка /es-es/** | выпавшие статьи перенесли в /es-es/, потом вернули на дефолтные URL | 08–11.2025 | заметного эффекта нет |
| **casino.saloncascabel.com** | полная копия сайта, canonical на основной домен, hreflang es / es-ES / es-MX → поддомен, x-default → основной | 11–30.12.2025 | поддомен 16 ключей в топ-10 на 16.12. Основной домен к 01.01 упал до 3 ключей. После удаления поддомена основной частично вернулся |
| **saloncascabel.eu.com** | свежерег, все посты скопированы в корень и /es-es/, canonical на .com | 20.01 – 04.03.2026 | сам eu.com — максимум 1 ключ в топ-10. Мешал основному, перехватывая платёжки |
| **7 поддоменов** casinos-online-nuevos, sin-registro, casino-paypal, deposito1euro, sinverificacion, sinlicencia, casinos-bizum | статьи вынесены на главные поддоменов | 24.02 – 07.05.2026 | 0 ключей в топ-50. Основной домен к 05.03 выпал из топ-10 |
| **SLD co.com** | главная коммерческая страница на домене второго уровня, остальные статьи скрыты (по аналогии с mejorescasinosespanoles.co.com) | 14–26.05.2026 | без видимого эффекта. 21.05: «откатить к первоначальному виду, без схем» |
| **casinoteca.es** | 301 «раз в раз» на брендовый свежерег, следы змеи (лого, футер) удаляются | с 31.08.2026 | рост до 31 ключа в топ-10 к 02.10, к 23.10 ключей нет |

## Шаблон змеи как основа для других сайтов

На движке и дизайне змеи сделали:

- sesnsp.com (07.2024);
- chicken-road.org (12.2024);
- 7 доменов cazinouri-online.* (02.2025).

---

[← 03 · Деньги и продажа](03-money.md) · [← На главную](../README.md) · [Дальше: 05 · Работы →](05-works.md)
