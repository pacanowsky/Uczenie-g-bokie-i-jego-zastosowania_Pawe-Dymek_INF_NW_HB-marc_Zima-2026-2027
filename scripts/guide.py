"""Generate study notes from the local data audit. Requires ReportLab and Pillow."""

import json
import os
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

root = Path(__file__).resolve().parents[1]
os.chdir(root)
for key, mac, linux in [
    ("R", "Arial.ttf", "DejaVuSans.ttf"),
    ("B", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"),
]:
    p = Path("/System/Library/Fonts/Supplemental") / mac
    fm.registerFont(
        TTFont(
            key,
            str(p if p.exists() else Path("/usr/share/fonts/truetype/dejavu") / linux),
        )
    )
W, H = A4
Path("output/pdf").mkdir(exist_ok=True, parents=True)
c = Canvas("output/pdf/FreshCheck_AI.pdf", pagesize=A4)
c.setTitle("FreshCheck AI | Od zdjęcia jabłka do decyzji sortera")
c.setAuthor("FreshCheck AI • Materiały do nauki")
dark = "#103A32"
green = "#08765C"
mint = "#DDF4E9"
lime = "#D6F77E"
gray = "#47655D"
paper = "#F8FAF6"
ink = "#203A34"
white = "#FFFFFF"
rust = "#A54929"


def rect(x, y, w, h, fill, r=0):
    c.setFillColor(HexColor(fill))
    c.roundRect(x, H - y - h, w, h, r, fill=1, stroke=0)


def txt(x, y, s, size=12, font="R", color=ink, align="left"):
    c.setFillColor(HexColor(color))
    c.setFont(font, size)
    assert fm.stringWidth(s, font, size) < W - 25, (s, size)
    (c.drawRightString if align == "right" else c.drawString)(x, H - y, s)


def wrap(x, y, s, w=499, size=12, leading=17, font="R", color=ink):
    for line in simpleSplit(s, font, size, w):
        txt(x, y, line, size, font, color)
        y += leading
    return y


def nextpage():
    global page
    page += 1
    rect(0, 0, W, H, paper)
    txt(46, 45, "FreshCheck AI", 14, "B", green)
    txt(
        549, 45, "UCZENIE GŁĘBOKIE     /     MATERIAŁY DO OBRONY", 9, "B", gray, "right"
    )
    rect(46, 60, 503, 1, "#C9DBD3")
    rect(46, 792, 503, 1, "#C9DBD3")
    txt(
        46,
        811,
        "SORTOWANIE JABŁEK     /     WYNIKI I METODY     •     12.12.2026",
        8,
        "B",
        gray,
    )
    txt(549, 812, f"{page:02}", 11, "B", green, "right")


def begin(section, title, lead):
    nextpage()
    txt(46, 90, section.upper(), 10, "B", green)
    size = min(27, 499 / fm.stringWidth(title, "B", 1))
    txt(46, 128, title, size, "B", dark)
    return wrap(46, 156, lead, 500, 13, 18, "R", gray) + 15


def block(y, name, body):
    txt(46, y + 8, name, 15, "B", dark)
    return wrap(46, y + 31, body, 500, 11.8, 16) + 14


def panel(y, title, body):
    lines = simpleSplit(body, "R", 12, 464)
    h = 59 + len(lines) * 17
    rect(46, y, 503, h, dark, 11)
    txt(64, y + 24, title, 11, "B", lime)
    wrap(64, y + 47, body, 464, 12, 17, "R", white)
    return y + h + 22


def table(y, rows, widths):
    for j, row in enumerate(rows):
        lines = [
            simpleSplit(t, "B" if j == 0 else "R", 11, w - 20)
            for w, t in zip(widths, row)
        ]
        h = 14 + 15 * max(map(len, lines))
        rect(46, y, 503, h, green if j == 0 else (mint if j % 2 else "#EDF3EE"), 4)
        x = 46
        for ll, w in zip(lines, widths):
            for i, line in enumerate(ll):
                txt(
                    x + 10,
                    y + 20 + 15 * i,
                    line,
                    11,
                    "B" if j == 0 else "R",
                    white if j == 0 else ink,
                )
            x += w
        y += h + 2
    return y + 21


def end(y, q):
    print(page, round(y))
    assert y <= 732, (page, y)
    rect(46, 733, 503, 43, mint, 8)
    wrap(57, 750, q, 481, 10, 13, "B", green)
    c.showPage()


def lesson(section, title, lead, parts, q):
    y = begin(section, title, lead)
    for p in parts:
        if p[0] == "!":
            y = panel(y, *p[1:])
        elif p[0] == "#":
            y = table(y, *p[1:])
        else:
            y = block(y, *p)
    end(y, q)


page = 1
rect(0, 0, W, H, dark)
txt(44, 55, "FRESHCHECK     /     ZESZYT PROJEKTOWY", 11, "B", lime)
txt(44, 122, "FreshCheck AI", 44, "B", white)
txt(44, 159, "Od zdjęcia jabłka do decyzji sortera", 23, "B", white)
txt(44, 192, "Detekcja wad  /  YOLO  /  Gradienty  /  Ocena modelu", 13, "R", lime)
c.drawImage("docs/ssda.jpg", 44, H - 561, width=507, height=338)
txt(
    44,
    582,
    "Zdjęcia SSDA [1]. Turkusowe ramki pokazują adnotacje autorów po przeliczeniu.",
    10,
    "R",
    white,
)
txt(44, 633, "ZAKRES", 10, "B", lime)
txt(44, 657, "Augmentacja   /   Transfer wiedzy   /   Rozdzielczość", 14, "B", white)
rect(44, 690, 507, 92, "#205346", 12)
txt(61, 714, "STAN NA 12.12.2026     •     12 TRENINGÓW YOLO11n", 10, "B", lime)
wrap(
    61,
    736,
    "Jak odróżnić trafne wykrycie od fałszywego alarmu? Na stronach 17–20 znajdziesz wyniki, zdjęcia z testu i instrukcję pokazu.",
    470,
    12,
    17,
    "R",
    white,
)
c.showPage()
lesson(
    "01   /   Cel",
    "Co sortujemy i po co?",
    "Na stanowisku kontrolnym widać jedno jabłko. Kamera rejestruje kolejne strony owocu. System wskazuje podejrzane obszary i proponuje tor sortowania.",
    [
        (
            "Decyzja hurtowni",
            "Przepuszczenie uszkodzonej sztuki może prowadzić do reklamacji. Niesłuszne odseparowanie dobrej sztuki obniża uzysk. Dodatkowa kontrola zajmuje czas pracownika. Te trzy koszty można porównać w jednej symulacji.",
        ),
        (
            "!",
            "Hipoteza przed treningiem",
            "Przy podobnej częstości błędnego odsuwania dobrych sztuk analiza ośmiu widoków zmniejszy udział przepuszczonych jabłek z widoczną wadą w porównaniu z jednym widokiem. Ograniczymy też udział kontroli ręcznych.",
        ),
        (
            "Dwa poziomy oceny",
            "Na zdjęciu sprawdzamy, czy sieć poprawnie położyła ramkę. Na poziomie owocu sprawdzamy, którą drogą pojechał. Trafna lokalizacja plamki może prowadzić do błędnej decyzji handlowej, jeśli ta plamka jest dopuszczalna.",
        ),
        (
            "Granice projektu",
            "Kamera RGB widzi powierzchnię dostępną z danej perspektywy. Jeden obrót może pominąć zagłębienia przy osi. Wady wewnętrzne, bezpieczeństwo żywności i decyzja o utylizacji wykraczają poza zakres tej metody.",
        ),
        (
            "Jak korzystać z zeszytu",
            "Strony 3–5 opisują dane, 6–10 wyjaśniają sieć i jej trening, 11–14 prowadzą przez eksperyment, a 15–16 pomagają przygotować odpowiedzi na obronę.",
        ),
    ],
    "Na obronie wyjaśnij, dlaczego dokładne ramki nie wystarczą do podjęcia decyzji handlowej.",
)
lesson(
    "02   /   Źródła",
    "Dwa zbiory, dwie różne etykiety",
    "Jedno zdjęcie może mieć etykietę całego obrazu albo kilka ramek. Ten wybór decyduje o tym, czego sieć może się nauczyć.",
    [
        (
            "SSDA • lokalizacja zmian [1]",
            "710 zdjęć jabłek Fuji. W pobranej wersji wszystkie obrazy mają 1024 × 1024 piksele. Każdy ma przynajmniej jedną ramkę. W plikach występują identyfikatory 0 i 1. README nie definiuje jednoznacznie znaczenia obu numerów.",
        ),
        (
            "!",
            "Decyzja projektowa",
            "Łączymy obie etykiety w jedną klasę „wada powierzchni”. Zachowujemy oryginalne adnotacje. Nie przypisujemy identyfikatorom nazw „zdrowe” i „zgniłe”. Przed użyciem do oceny handlowej potrzebna jest weryfikacja rodzaju zmian.",
        ),
        (
            "Mendeley Data • klasyfikacja [2]",
            "Wybieramy oryginalne zdjęcia jabłek z kategorii świeże i zgniłe. Zdjęcie z etykietą całego owocu pozwala trenować klasyfikator. Mamy po 200 oryginałów obu klas, bez ramek.",
        ),
        (
            "Czego brakuje do testu produkcyjnego",
            "Potrzebujemy także dobrych sztuk z tej samej kamery, przy podobnym świetle i na tym samym tle. Gdy wszystkie dobre jabłka pochodzą z jednego studia, model może skojarzyć klasę z tłem. Zdjęcia bez widocznej wady oznaczamy pustym plikiem dopiero po przeglądzie.",
        ),
        (
            "Jak odtworzyć podział?",
            "Skrypt prepare.py pobiera wskazaną wersję SSDA i buduje zbiór. Skrypt check.py porównuje zawartość plików z manifestem i sprawdza poprawność ramek.",
        ),
    ],
    "Pytanie kontrolne • Dlaczego nie można wstawić zdjęcia zgniłego jabłka bez ramek do treningu detektora jako tła?",
)
lesson(
    "03   /   Audyt danych",
    "Jak unikamy przecieku danych?",
    "W oryginale 568 zdjęć służy do uczenia, a 142 do walidacji. Aż 45 grup czasowych ma obrazy po obu stronach tego podziału.",
    [
        (
            "Grupowanie przed losowaniem",
            "Porządkujemy zdjęcia według czasu z nazwy pliku. Odstęp powyżej sekundy rozpoczyna nową grupę. Otrzymaliśmy 557 grup. Losujemy całe grupy z ziarnem 42. To przybliżenie sesji zdjęciowej. Nie znamy identyfikatorów wszystkich owoców.",
        ),
        (
            "#",
            [
                ["Część", "Grupy", "Zdjęcia", "Ramki"],
                ["Trening", "389", "495", "1051"],
                ["Walidacja", "84", "110", "251"],
                ["Test", "84", "105", "210"],
                ["Razem", "557", "710", "1512"],
            ],
            [182, 105, 110, 106],
        ),
        (
            "Wyniki kontroli plików",
            "710 różnych skrótów SHA-256 zdjęć, komplet par JPG i TXT. W źródle naliczyliśmy 624 ramki klasy 0 i 888 klasy 1. Dolną krawędź jednej ramki przycięliśmy do granicy obrazu. Zmiana dotyczy tylko przygotowanej kopii.",
        ),
        (
            "Do czego służy każdy podzbiór?",
            "Na treningu aktualizujemy wagi. Na walidacji wybieramy ustawienia, epokę oraz progi. Test otwieramy po zamrożeniu tych decyzji. Oglądanie wyniku testowego po każdej zmianie przekształca test w kolejną walidację.",
        ),
    ],
    "Sprawdź samodzielnie • python scripts/check.py porównuje pliki z manifestem i kontroluje rozłączność grup.",
)
y = begin(
    "04   /   Adnotacje",
    "Jak czytać ramkę YOLO?",
    "Jeden wiersz TXT opisuje jeden obiekt. Współrzędne odnoszą się do całego obrazu. Początek układu jest w lewym górnym rogu. [3]",
)
y = panel(
    y,
    "Przykład dydaktyczny  •  obraz 1024 × 1024",
    "0     0.5000     0.3750     0.2500     0.1250\nklasa     środek x     środek y     szerokość     wysokość",
)
rect(47, y, 192, 192, "#DCE7DE", 6)
for j in range(1, 8):
    rect(47 + 24 * j, y, 0.6, 192, "#BED2C4")
    rect(47, y + 24 * j, 192, 0.6, "#BED2C4")
rect(119, y + 60, 48, 24, green, 2)
rect(141, y + 70, 4, 4, lime)
txt(51, y + 13, "(0, 0)", 9, "B", dark)
txt(230, y + 184, "(1024, 1024)", 9, "B", dark, "right")
txt(263, y + 19, "Przeliczenie na piksele", 15, "B", dark)
wrap(
    263,
    y + 46,
    "Środek leży w (512, 384). Szerokość to 256 px, a wysokość 128 px. Odejmujemy i dodajemy połowę obu wymiarów.",
    274,
)
wrap(
    263,
    y + 130,
    "Lewy górny róg = (384, 320)\nPrawy dolny róg = (640, 448)",
    275,
    12,
    20,
    "B",
    green,
)
y = block(
    y + 215,
    "Co oznacza brak ramki?",
    "W obrazie zweryfikowanym jako czysty można zapisać pustą adnotację. W obrazie niesprawdzonym brak etykiety może być przeoczeniem. Wówczas model uczyłby się tłumić właściwe wykrycie.",
)
y = block(
    y,
    "Jak małe są zaznaczone obszary?",
    "Mediana krótszego boku ramki w SSDA to 49,2 px. Po przeskalowaniu obrazu do 640 px pozostaje około 31 px. Dlatego warto zbadać również większe wejście i zmierzyć jego koszt czasowy.",
)
end(
    y,
    "Ćwiczenie • Jeżeli szerokość obrazu spadnie o połowę, znormalizowana szerokość ramki pozostanie taka sama.",
)
lesson(
    "05   /   Sieć splotowa",
    "Co widzi sieć neuronowa?",
    "Obraz RGB to tablica liczb. W PyTorch paczka ośmiu obrazów może mieć kształt [8, 3, 640, 640]. Kolejne osie to próbka, kanał, wysokość i szerokość.",
    [
        (
            "Splot krok po kroku",
            "Filtr 3 × 3 przesuwa się po obrazie. W każdym miejscu mnoży wartości pikseli przez odpowiednie wagi, sumuje iloczyny i dodaje bias. Te same wagi działają w różnych miejscach. Dzięki temu filtr może wykryć krawędź zarówno przy ogonku, jak i z boku jabłka.",
        ),
        (
            "!",
            "Policz parametry prostej warstwy",
            "Przy trzech kanałach wejściowych jeden filtr 3 × 3 ma 27 wag. Z jednym biasem daje 28 parametrów. Dla 16 filtrów otrzymujemy 448 parametrów. To przykład Conv2D z biasem, bez normalizacji.",
        ),
        (
            "Dlaczego potrzebujemy nieliniowości?",
            "Bez aktywacji złożenie warstw liniowych i przesunięć dałoby kolejne przekształcenie afiniczne. ReLU przepuszcza wartości dodatnie i zeruje ujemne. SiLU mnoży wartość przez jej sigmoidę. Takie funkcje pozwalają łączyć lokalne cechy w bardziej złożone wzorce.",
        ),
        (
            "Kiedy ginie mała plamka?",
            "Krok splotu równy 2 może zmniejszyć rozdzielczość mapy około dwukrotnie. Głębsze warstwy obejmują większy fragment owocu, lecz słabiej oddają małe szczegóły. Detektor korzysta z map o kilku rozdzielczościach.",
        ),
        (
            "Pułapka",
            "Czarne tło, blik lampy lub kielich jabłka mogą stać się skrótem dla modelu. Trzeba obejrzeć fałszywe alarmy oraz sprawdzić zmianę oświetlenia.",
        ),
    ],
    "Na obronie • Czym różni się parametr od hiperparametru? Waga jest uczona, a rozmiar wejścia ustala eksperymentator.",
)
lesson(
    "06   /   Detekcja",
    "Od obrazu do ramki w YOLO11",
    "Wersja startowa to YOLO11n do detekcji. Litera n oznacza mały wariant. Wybieramy go jako punkt odniesienia przed pomiarem czasu i jakości. [3–4]",
    [
        (
            "#",
            [
                ["Etap", "Zadanie w FreshCheck"],
                [
                    "Wejście",
                    "Ujednolicenie rozmiaru i skali pikseli. Zachowujemy geometrię ramki.",
                ],
                [
                    "Backbone",
                    "Tworzy mapy cech, od krawędzi do bardziej złożonych wzorów.",
                ],
                [
                    "Neck",
                    "Łączy szczegóły z płytszych warstw z kontekstem z głębszych.",
                ],
                [
                    "Głowica",
                    "Przewiduje położenie ramek i wyniki klas dla wielu kandydatów.",
                ],
                ["NMS", "Ogranicza powtarzające się wykrycia tej samej zmiany."],
            ],
            [120, 383],
        ),
        (
            "Która ramka zostanie?",
            "Po odcięciu bardzo słabych kandydatów NMS wybiera ramkę o wysokim wyniku i tłumi mocno nakładające się propozycje tej samej klasy. Zbyt agresywne tłumienie może połączyć dwie sąsiednie wady.",
        ),
        (
            "!",
            "Trzy różne progi",
            "Próg wyniku detekcji filtruje propozycje. Próg IoU w NMS ogranicza powtórzenia. Próg decyzji sortera stosujemy do całej sekwencji jabłka. Zmienianie ich jednocześnie utrudnia interpretację wyniku.",
        ),
        (
            "Jedna klasa nadal wymaga nauki",
            "Sieć musi odróżniać miejsca z wadą od tła i wyznaczać współrzędne. Wynik ramki mówi o dopasowaniu do adnotacji. Nie określa stopnia zepsucia jabłka.",
        ),
    ],
    "Pytanie • Kiedy wystarczyłby klasyfikator? Gdy wystarczy etykieta całego zdjęcia i nie potrzebujemy lokalizacji.",
)
lesson(
    "07   /   Funkcja straty",
    "Za co model dostaje karę?",
    "Podczas treningu liczymy stratę. Mniejsza wartość oznacza lepsze dopasowanie do zadanego celu treningowego. Nie jest ona odsetkiem skuteczności.",
    [
        (
            "!",
            "Schemat straty detektora [4]",
            "L = a · L_box + b · L_cls + c · L_dfl\nWspółczynniki sterują udziałem zadań w aktualizacji wag. Wartości poszczególnych składników mają różne skale.",
        ),
        (
            "L_box • położenie prostokąta",
            "IoU to pole przecięcia podzielone przez pole sumy zbiorów. Gdy pola dwóch ramek wynoszą 100 i 80, a wspólna część ma 60, IoU = 60 / (100 + 80 − 60) = 0,50. CIoU uwzględnia dodatkowo odległość środków i proporcje boków.",
        ),
        (
            "L_cls • odpowiedź klasy",
            "Binarna entropia krzyżowa (BCE) porównuje wynik z celem. Przy celu 1 i prognozie 0,8 kara wynosi −ln(0,8) ≈ 0,223. Przy prognozie 0,1 wynosi około 2,303. Implementacja detekcji może przypisywać kandydatom cele pośrednie.",
        ),
        (
            "L_dfl • precyzja krawędzi",
            "Distribution Focal Loss uczy rozkładu odległości do boku ramki. Dla odległości 3,2 cel przypisuje wagę 0,8 do przedziału 3 oraz 0,2 do przedziału 4. Pozwala to odtworzyć wartość pomiędzy liczbami całkowitymi.",
        ),
        (
            "Co sprawdzamy na wykresie?",
            "Jeśli strata treningowa spada, a walidacyjna rośnie przez kilka epok, podejrzewamy przeuczenie. Sprawdzamy również miary detekcji oraz jakość adnotacji.",
        ),
    ],
    "Zadanie • Przy polach 100, 100 i przecięciu 80 otrzymasz IoU = 80 / 120 ≈ 0,667.",
)
lesson(
    "08   /   Rachunek różniczkowy",
    "Gradient na jednej wadze",
    "Przykład dotyczy jednego neuronu klasyfikującego cechę plamki. Uproszczenie pozwala policzyć pełną aktualizację ręcznie. Skrypt scripts/gradient.py powtarza ten rachunek.",
    [
        (
            "Krok 1. Przejście w przód",
            "Wejście x = 2, waga w = 0,3, bias b = −0,1, etykieta y = 1. Logit z = w · x + b = 0,5. Sigmoida daje p = 1 / (1 + exp(−z)) = 0,62246. Dla y = 1 strata BCE wynosi −ln(p) = 0,47408.",
        ),
        (
            "Krok 2. Reguła łańcuchowa",
            "Dla y = 1 pochodna straty po p wynosi −1/p. Pochodna sigmoidy po z to p · (1 − p). Pochodna z po w wynosi x. Mnożymy te trzy czynniki. W ogólnym przypadku dla BCE i sigmoidy otrzymujemy poniższy wzór.",
        ),
        (
            "!",
            "Krok 3. Znak i wielkość zmiany",
            "dL/dw = (p − y) · x = (0,62246 − 1) · 2 ≈ −0,75508\nw_nowe = w − lr · dL/dw = 0,3 − 0,1 · (−0,75508) ≈ 0,37551\nUjemna pochodna oznacza, że mały wzrost wagi obniża stratę.",
        ),
        (
            "Krok 4. Sprawdzenie",
            "Zostawiamy bias bez zmian. Po aktualizacji wagi strata spada z 0,47408 do 0,41971. Dla całej sieci gradient to wektor pochodnych po wszystkich uczonych parametrach. Każdy element opisuje lokalną wrażliwość straty.",
        ),
        (
            "Kontrola numeryczna",
            "Liczymy [L(w+h) − L(w−h)] / (2h) przy h = 0,00001. Skrypt porównuje wynik z pochodną analityczną. Bardzo mały krok nasila błędy zaokrąglenia.",
        ),
    ],
    "Na obronie • Dla tej samej cechy i y = 0 pochodna wyniosłaby +1,24492. Krok SGD zmniejszyłby wagę.",
)
lesson(
    "09   /   Optymalizacja",
    "Jak gradient trafia do filtrów?",
    "Wiele warstw tworzy graf operacji. Algorytm wstecznej propagacji błędu przechodzi ten graf od straty do parametrów, ponownie wykorzystując wcześniejsze obliczenia.",
    [
        (
            "#",
            [
                ["Operacja w PyTorch", "Znaczenie"],
                [
                    "optimizer.zero_grad()",
                    "Czyścimy gradienty przed niezależnym krokiem. PyTorch domyślnie je sumuje.",
                ],
                ["model(batch)", "Liczymy predykcje na paczce obrazów."],
                [
                    "loss.backward()",
                    "Autograd oblicza pochodne straty. Tu jeszcze nie zmieniamy wag.",
                ],
                [
                    "optimizer.step()",
                    "Optymalizator korzysta z gradientów i aktualizuje parametry.",
                ],
            ],
            [166, 337],
        ),
        (
            "Batch, epoka i learning rate",
            "Dla 495 obrazów i paczki 8 otrzymamy 62 paczki na epokę, jeśli nie odrzucimy końcówki. Przy akumulacji gradientów aktualizacji może być mniej. Za duży krok może powodować skoki straty. Za mały utrudnia zbieżność w dostępnym czasie.",
        ),
        (
            "SGD i AdamW",
            "SGD odejmuje gradient pomnożony przez krok uczenia. Momentum wykorzystuje też poprzedni kierunek. AdamW stosuje średnie gradientów i ich kwadratów, a osłabianie wag realizuje oddzielnie. W pierwszym porównaniu ustawiamy tę samą metodę dla obu sieci.",
        ),
        (
            "Transfer learning",
            "Początkowe filtry z modelu wstępnie wytrenowanego już wykrywają ogólne krawędzie i tekstury. Po zmianie liczby klas część głowicy wymaga nauki. Zamrożenie warstw blokuje aktualizację ich parametrów.",
        ),
    ],
    "Ćwiczenie • Wyjaśnij różnicę między backward() i step(). Pierwsze oblicza gradient, drugie aktualizuje wagi.",
)
lesson(
    "10   /   Plan zespołu",
    "Trzy eksperymenty, jeden test",
    "Każdy trenuje sieć, porównuje dwa warianty i analizuje błędne wykrycia. Proponowany podział uwzględnia przejście z klasyfikacji całego owocu na detekcję YOLO.",
    [
        (
            "Eksperyment 1 • augmentacja",
            "YOLO11n z małą zmiennością jasności i odbiciem poziomym kontra wariant bez tych zmian. Ustalamy identyczne pozostałe transformacje. Sprawdzamy, czy model lepiej radzi sobie przy zmianie światła. Nie dodajemy do walidacji kopii treningowych.",
        ),
        (
            "Eksperyment 2 • transfer wiedzy",
            "Porównanie YOLO11n z wagami wstępnymi oraz tej samej architektury z losową inicjalizacją. Zachowujemy budżet epok. Sprawdzamy, czy transfer ułatwia osiągnięcie dobrej precyzji i czułości przy małej liczbie zdjęć.",
        ),
        (
            "Eksperyment 3 • rozdzielczość",
            "YOLO11n przy 640 i 960 px. Sprawdzamy zmiany czułości dla małych ramek i medianę czasu analizy obrazu na tym samym urządzeniu. Próg 32 px dał pustą grupę. Używamy 42,5 px, czyli pierwszego kwartylu krótszego boku ramki na treningu po zaokrągleniu.",
        ),
        (
            "!",
            "Wspólny punkt odniesienia",
            "Bazą jest YOLO11n z wagami wstępnymi, 640 px, paczka 8, AdamW, początkowy lr = 0,001 i 12 epok. Trzy ziarna losowe 42, 43 i 44. Wspólny wariant liczymy jeden raz dla każdego ziarna. Wszystkie treningi wykonano na Apple M1 Max (MPS).",
        ),
        (
            "Co zapisuje każdy autor?",
            "Konfigurację, wersje bibliotek, identyfikator zbioru, wyniki walidacji, wykres strat, czas, przykłady pomyłek i wniosek. Warianty łączy wspólny manifest.",
        ),
    ],
    "Na obronie • Jeśli jednocześnie zmienisz trzy parametry, nie dowiesz się, który odpowiada za poprawę.",
)
lesson(
    "11   /   Metryki",
    "Jak mierzymy skuteczność?",
    "Na poziomie ramki łączymy predykcję z jedną adnotacją właściwej klasy przy ustalonym progu IoU. Na poziomie jabłka oceniamy decyzję raz na całą sztukę.",
    [
        (
            "TP, FP i FN",
            "TP to poprawnie wykryta wada. FP oznacza fałszywy alarm lub dodatkową ramkę bez dopasowania. FN oznacza pominiętą wadę. W detekcji liczba wszystkich możliwych ramek tła nie ma prostej interpretacji, więc zwykła accuracy jest mało użyteczna.",
        ),
        (
            "!",
            "Przykład rachunkowy • liczby wymyślone do ćwiczenia",
            "Przy 80 TP, 20 FP i 10 FN precyzja = 80 / 100 = 80,0%.\nCzułość = 80 / 90 ≈ 88,9%. F1 = 2TP / (2TP + FP + FN) ≈ 84,2%.\nTo metryki dla konkretnego progu wyniku detekcji.",
        ),
        (
            "AP i mAP",
            "Zmieniając próg wyniku, dostajemy krzywą precyzja–czułość. AP podsumowuje pole pod jej interpolowaną postacią. mAP uśrednia AP po klasach. Przy jednej klasie ta średnia jest równa AP dla tej klasy.",
        ),
        (
            "mAP50 a mAP50–95",
            "Pierwsza miara wymaga IoU co najmniej 0,50. Druga uśrednia wynik dla dziesięciu progów od 0,50 do 0,95 co 0,05. Duża różnica może wskazywać niedokładne granice wykrytych obszarów.",
        ),
        (
            "Porównanie modeli",
            "Raportujemy średnią i odchylenie standardowe z trzech treningów. Te liczby opisują zmienność treningu. Nie zastępują osobnego testu na nowych dostawach.",
        ),
    ],
    "Co oznacza wysoka precyzja i niska czułość? Niewiele fałszywych alarmów wśród wykryć, ale wiele pominiętych wad.",
)
lesson(
    "12   /   Analiza wielu perspektyw",
    "Jak połączyć osiem ujęć?",
    "Zbieramy maksymalny wynik ramki na każdym poprawnym zdjęciu. Bez wykrycia wpisujemy 0. Niepełnej serii aplikacja nie przekazuje na przenośnik.",
    [
        (
            "#",
            [
                ["Kąt", "0°", "45°", "90°", "135°", "180°", "225°", "270°", "315°"],
                [
                    "Wynik",
                    "0,09",
                    "0,17",
                    "0,69",
                    "0,96",
                    "0,98",
                    "0,57",
                    "0,20",
                    "0,06",
                ],
            ],
            [71] + [54] * 8,
        ),
        (
            "Przykład z symulatora",
            "Pierwsze ujęcie daje 0,09, maksimum 0,98, a drugi najwyższy wynik 0,96. Średnia to 0,465. W tym przykładzie wiele słabych ujęć rozmywa sygnał ukrytej wcześniej wady.",
        ),
        (
            "!",
            "Prototyp decyzji",
            "Co najmniej dwa wyniki od 0,70 kierują owoc na boczny tor. Jeżeli wszystkie wyniki są poniżej 0,30, owoc jedzie prosto. W innych przypadkach trafia do kontroli. Są to przykładowe progi do późniejszego strojenia.",
        ),
        (
            "Błąd jednej perspektywy",
            "Maksimum reaguje na pojedynczy blik. Drugi najwyższy wynik tłumi taki przypadek, ale może pominąć zmianę widoczną tylko raz. Sąsiednie zdjęcia są powiązane. Dwóch wyników 0,9 nie można traktować jak niezależnych potwierdzeń.",
        ),
        (
            "Czego wymaga uczciwy test?",
            "Nagrać pilotażowo 30–50 różnych jabłek z obu klas, po osiem ujęć. Jeden owoc to jedna obserwacja. Ustalić pierwsze ujęcie przed analizą, a następnie porównać obie reguły na dokładnie tych samych sztukach.",
        ),
    ],
    "Pytanie • Czy obrót fotografii w edytorze zastępuje obracanie jabłka? Nie, bo nie odsłania nowych fragmentów skórki.",
)
lesson(
    "13   /   Decyzja biznesowa",
    "Kiedy popychacz ma zadziałać?",
    "Każda pozycja przenośnika ma swój identyfikator. Zapisujemy decyzję dla tej pozycji i uruchamiamy właściwy tor dopiero po dojechaniu owocu.",
    [
        (
            "!",
            "Przykład czasowy • uproszczona symulacja",
            "Odległość od kamery do popychacza wynosi 0,60 m, a prędkość 0,20 m/s. Przejazd zajmuje 3 s. Przy 0,15 s na analizę i 0,10 s na reakcję pozostaje 2,75 s zapasu od chwili ostatniego zdjęcia.",
        ),
        (
            "Gdy linia zwalnia",
            "Zwykły timer może wskazać niewłaściwą sztukę. W projekcie przemysłowym można powiązać identyfikator gniazda z pomiarem przesuwu rolek i sprawdzić obecność owocu. W demonstracji śledzimy współrzędną na ekranie.",
        ),
        (
            "Jak liczyć koszt?",
            "Przykładowy koszt partii to liczba przepuszczonych wadliwych sztuk razy koszt pominięcia, plus liczba odseparowanych dobrych sztuk razy utrata wartości, plus liczba kontroli razy koszt kontroli. Kwoty powinna podać hurtownia.",
        ),
        (
            "Przykład dydaktyczny",
            "Przy 4 pominięciach po 3 zł, 10 błędnych odseparowaniach po 0,80 zł i 30 kontrolach po 0,20 zł suma wynosi 26 zł. Porównujemy koszty dla tej samej partii. Wynik nie uwzględnia sprzętu, przestojów, energii ani utrzymania.",
        ),
        (
            "Co pokazać na ekranie?",
            "Otwórz index.html, zatrzymaj obraz, zmień próg i pokaż kolejną decyzję. Użyj przycisku „Od początku”, żeby odtworzyć tę samą serię. Liczby są zapisane w kodzie symulatora.",
        ),
    ],
    "Kontrola eksperymentu • System kierujący 100% owoców do człowieka nie spełnia celu automatyzacji.",
)
lesson(
    "14   /   Obrona",
    "Pytania, które warto przećwiczyć",
    "Odpowiadaj własnymi słowami. Przy każdym pytaniu oddziel wykonane pomiary od założeń i od planowanych eksperymentów.",
    [
        (
            "Dlaczego YOLO, skoro w kadrze jest jedno jabłko?",
            "Lokalizujemy małe zmiany skórki. Dzięki ramkom możemy pokazać operatorowi podejrzany fragment. Gdyby celem była tylko etykieta całego owocu, porównalibyśmy rozwiązanie z prostszym klasyfikatorem.",
        ),
        (
            "Czy sieć rozpoznaje zgniliznę?",
            "SSDA uczy lokalizacji różnych skaz powierzchni. Bez osobnej oceny rodzaju i ciężkości uszkodzenia nie mamy podstaw do wnioskowania o przydatności owocu.",
        ),
        (
            "Co zostało już zweryfikowane?",
            "Sprawdziliśmy obrazy, współrzędne, podział i skróty plików. Znamy liczebności zbioru. Na 105 odłożonych zdjęciach oceniliśmy lokalizację zmian. Decyzję o losie jabłka pokazuje symulacja.",
        ),
        (
            "Jak sprawdzimy, czy działa obracanie?",
            "Porównamy pierwszy kadr i osiem kadrów tych samych owoców. Uzgodnimy przed testem dopuszczalny udział błędnych odseparowań i kontroli ręcznych. Jeśli nie da się spełnić limitów, raportujemy to wprost.",
        ),
        (
            "Co z zielonymi jabłkami i nową kamerą?",
            "Potrzebny jest dodatkowy test na nowych odmianach i warunkach. Podajemy wynik osobno dla każdego źródła. Nie wyciągamy wniosków o całej hurtowni ze zdjęć Fuji.",
        ),
        (
            "Jaki jest największy brak danych?",
            "Brakuje opisanych sekwencji pełnych obrotów i czystych owoców w identycznych warunkach. Bez nich nie znamy rzeczywistej stopy błędnego odsuwania zdrowych sztuk.",
        ),
    ],
    "Próba generalna • W minutę wyjaśnij kolejno cel projektu, dane, sposób uczenia, metrykę i największe ograniczenie.",
)
y = begin(
    "15   /   Materiały",
    "Co otworzyć przed obroną?",
    "Pliki są w katalogu Projekt. Do przeglądania PDF i symulatora nie potrzeba Pythona. Skrypty uruchamiamy z katalogu głównego projektu.",
)
y = table(
    y,
    [
        ["Plik", "Zawartość"],
        ["scripts/gradient.py", "Pochodna analityczna, numeryczna i jeden krok SGD."],
        ["scripts/prepare.py", "Odtworzenie podziału, etykiet i podglądu SSDA."],
        ["scripts/check.py", "Kontrola sum plików i granic ramek."],
        ["docs/manifest.csv", "Przypisanie obrazów do grup i części eksperymentu."],
        ["docs/apples.csv", "200 zdjęć świeżych i 200 zgniłych jabłek z Mendeley."],
        ["data/yolo/data.yaml", "Lokalne ścieżki do zbiorów i nazwa klasy."],
    ],
    [156, 347],
)
txt(46, y, "Źródła i dokumentacja", 16, "B", dark)
for name, url in [
    (
        "[1] Bui Ngoc Han Nguyen • SSDA, v1.0, CC BY 4.0",
        "https://doi.org/10.5281/zenodo.10957715",
    ),
    (
        "[2] Sultana, Jahan, Uddin • Fresh and Rotten Fruits, CC BY 4.0",
        "https://doi.org/10.17632/bdd69gyhv8.1",
    ),
    (
        "[3] Ultralytics • etykiety detekcji i modele YOLO11",
        "https://docs.ultralytics.com/datasets/detect/",
    ),
    (
        "[4] Ultralytics • implementacja funkcji straty, wersja 8.4.235",
        "https://github.com/ultralytics/ultralytics/blob/v8.4.235/ultralytics/utils/loss.py",
    ),
    (
        "[5] Multi-Camera-Based Sorting System for Surface Defects of Apples",
        "https://doi.org/10.3390/s23083968",
    ),
]:
    y += 27
    txt(46, y, name, 11, "B", green)
    txt(46, y + 14, url, 9, "R", gray)
    c.linkURL(url, (45, H - y - 18, 549, H - y + 12), relative=0)
    y += 13
y = wrap(
    46,
    y + 43,
    "Na okładce wykorzystano zdjęcia SSDA [1] po zmniejszeniu i dodaniu ramek. Licencja CC BY 4.0. Zeszyt opracowano z pomocą AI jako materiał do nauki. Weryfikacja hipotezy pozostaje częścią przyszłego eksperymentu.",
    500,
    10,
    13,
    "R",
    gray,
)
end(
    y,
    "Przed obroną otwórz wykresy i wybierz jedną pomyłkę modelu, którą potrafisz wyjaśnić.",
)

from report import estimate, number, stability, test_text

data = json.loads(Path("results/metrics.json").read_text())
groups = data["groups"]
run = data["run"]
test = data["test"]
best = next(g for g in groups if run.startswith(g["variant"] + "_"))
stats = stability()
y = begin(
    "16   /   Walidacja",
    "Który model trafił do aplikacji?",
    "Każdy wiersz opisuje trzy treningi. Dla każdego ziarna wybieramy epokę o najwyższej mAP50–95. Tabela pokazuje średnią i odchylenie standardowe z próby.",
)
y = table(
    y,
    [["Wariant", "Piksele", "mAP50", "mAP50–95"]]
    + [
        [g["name"], str(g["size"]), estimate(g, "ap50"), estimate(g, "ap")]
        for g in groups
    ],
    [139, 70, 147, 147],
)
c.drawImage("results/curves.png", 46, H - y - 201, width=503, height=201)
y = block(
    y + 223,
    "Dlaczego patrzymy na prawy wykres?",
    "Lewa krzywa opisuje dopasowanie ramek do danych treningowych. Po prawej sprawdzamy, czy model potrafi znaleźć i precyzyjnie obrysować zmiany na innych zdjęciach. Każda linia jest średnią z trzech prób w danej epoce.",
)
y = block(
    y,
    "Wybór wag",
    f"Najwyższa średnia mAP50–95 wyniosła {number(best['ap'])}. Z tej grupy do aplikacji trafił środkowy wynik po uporządkowaniu trzech prób, czyli {run}. W ten sposób unikamy wybierania szczególnie udanego ziarna.",
)
end(
    y,
    "Wyniki wszystkich 144 epok są w pliku results/history.csv. Podział danych pozostaje ten sam we wszystkich próbach.",
)

base, aug, scratch, large = [g["ap"] for g in groups]


def delta(value):
    return f"{100 * value:+.2f}".replace(".", ",") + " p.p."


lesson(
    "17   /   Trzy porównania",
    "Co dała każda zmiana?",
    "Porównujemy każdy wariant z bazą. Różnice podajemy w punktach procentowych. Trzy ziarna pozwalają ocenić rozrzut, ale to wciąż jeden podział zdjęć.",
    [
        (
            "1. Czy zmiana jasności i odbicie pomagają?",
            f"Różnica mAP50–95 względem bazy wyniosła {delta(aug - base)}. Zmienialiśmy jednocześnie jasność i odbicie poziome. Żeby określić ich osobny wpływ, trzeba powtórzyć trening z każdą transformacją osobno.",
        ),
        (
            "2. Czy warto zacząć od gotowych wag?",
            f"Przewaga wag wstępnych nad losowym startem wynosi {delta(base - scratch)} po wyborze epoki. Przy 495 zdjęciach sieć ma niewiele przykładów, z których może nauczyć się filtrów od podstaw. Dłuższy trening mógłby zmienić wynik.",
        ),
        (
            "3. Czy warto zwiększyć obraz?",
            f"Zmiana z 640 na 960 px dała {delta(large - base)} mAP50–95. Obraz ma 2,25 razy więcej pikseli. Tabela pokazuje koszt tej zmiany i czułość dla ramek o krótszym boku poniżej 42,5 px.",
        ),
        (
            "#",
            [["Wariant", "F1", "F1 ciemniej", "Czułość małych", "Czas (ms)"]]
            + [
                [
                    g["name"],
                    number(s["f1"]),
                    number(s["dark"]),
                    number(s["small"]),
                    f"{s['ms']:.1f}".replace(".", ","),
                ]
                for g in groups
                for s in [stats[g["variant"]]]
            ],
            [127, 65, 99, 124, 88],
        ),
        (
            "Jak zmierzyliśmy odporność?",
            "Próg 0,35 i IoU 0,50 są wspólne. Drugi pomiar F1 wykorzystuje te same piksele RGB pomnożone przez 0,75. Czas to średnia z trzech median wykonania ONNX na CPU przy czterech wątkach. Pomijamy pierwszych pięć zdjęć, wczytywanie i NMS.",
        ),
    ],
    "Przyciemnienie obrazu to kontrolowany eksperyment. Nowa kamera może też zmienić ostrość i kolor światła.",
)
y = begin("18   /   Test", "Co model widzi na zdjęciu?", test_text(data))
for x, name, label in [(46, "hit", "Trafienie"), (305, "miss", "Pominięcie")]:
    c.drawImage("results/" + name + ".jpg", x, H - y - 244, width=244, height=244)
    txt(x, y + 265, label, 13, "B", dark)
y = (
    wrap(
        46,
        y + 290,
        "Zdjęcia SSDA [1]. Błękitny obrys oznacza adnotację, żółty pokazuje wynik YOLO. Po prawej żadna ramka nie osiągnęła ustalonego progu.",
        503,
        11,
        15,
        "R",
        gray,
    )
    + 20
)
y = block(
    y,
    "Skąd wziął się próg?",
    f"Na walidacji sprawdziliśmy wartości od 5% do 95% co jeden punkt procentowy. Wybraliśmy najniższy próg z maksymalnym F1 równym {number(data['validation']['f1'])}. Potem oceniliśmy zamrożony model na 105 zdjęciach.",
)
y = block(
    y,
    "Jak policzono AP?",
    "Na teście oceniamy wersję ONNX. Zachowujemy wyniki od 0,001 i stosujemy NMS przy IoU 0,70. Przypisujemy ramki w kolejności wyników i uśredniamy interpolowaną precyzję w 101 punktach czułości. Walidację treningową liczył Ultralytics.",
)
end(
    y,
    "Te dwie fotografie pokazują przykłady. Wynik liczbowy uwzględnia cały zbiór testowy.",
)
ext = data["external"]
lesson(
    "19   /   Demonstracja",
    "Jak pokazać działanie sortera?",
    "Zacznij od jednego zdjęcia. Kiedy publiczność zobaczy, co oznacza ramka, pokaż decyzję dla ośmiu kadrów i wyjaśnij ograniczenia.",
    [
        (
            "1. Inspekcja",
            "Otwórz FreshCheck.html. Wybierz przykład i przesuń próg detekcji. Zobacz, która ramka znika pierwsza. Suwak zmienia widok i eksport CSV. Wagi modelu pozostają te same.",
        ),
        (
            "2. Jeden pełny obrót",
            "Dodaj film jednego jabłka albo osiem zdjęć ponumerowanych w kolejności obrotu. Program pobiera środkowy kadr każdego z ośmiu przedziałów czasu. Nierówny obrót zmienia odległości kątowe między zdjęciami.",
        ),
        (
            "3. Sortowanie",
            "Kliknij „Na przenośnik”. Obserwuj słupki i popychacz. Zmień próg odseparowania i powtórz przejazd tej samej sztuki. W serii demo liczby są zapisane z góry. Przy własnych plikach pochodzą z detektora.",
        ),
        (
            "!",
            "Co stało się na zdjęciach z innego źródła?",
            f"Przy progu {test['cutoff']:.0%} model zwrócił ramkę na {ext['FreshApple']} z 200 zdjęć świeżych i {ext['RottenApple']} z 200 zdjęć zgniłych jabłek [2]. Świeże jabłko może mieć skazę, a zgnilizna może obejmować cały owoc. Brakuje ramek do oceny lokalizacji.",
        ),
        (
            "Wniosek dla hurtowni",
            "Możemy wskazać operatorowi fragmenty skórki. Przed automatycznym sortowaniem potrzebny jest test na dostawach z docelowej kamery. Dla każdej sztuki zapisz ocenę pracownika, osiem ujęć, proponowany tor i koszt pomyłki.",
        ),
    ],
    "Hipoteza o przewadze ośmiu ujęć pozostaje otwarta. Bez pełnych obrotów tych samych jabłek nie znamy odpowiedzi.",
)
c.save()
