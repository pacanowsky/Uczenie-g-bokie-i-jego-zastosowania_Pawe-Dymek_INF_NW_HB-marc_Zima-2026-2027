# FreshCheck | Kontrola jabłek w hurtowni

Jabłko obraca się na rolkach, a kamera ogląda je z kilku stron. YOLO11n zaznacza podejrzane miejsca na skórce. Symulator pokazuje, w którym momencie popychacz skierowałby owoc do kontroli lub na boczny tor.

[Zeszyt do obrony (PDF)](output/pdf/FreshCheck_AI.pdf) · [Notebook z wynikami](FreshCheck.ipynb) · [Dane i licencje](docs/SOURCES.md)

## Co udało się zmierzyć

Na 105 zdjęciach testowych sprawdziliśmy model `augment_44`. Przy progu 37% i IoU co najmniej 0,50 model znalazł 137 z 210 opisanych zmian. Pominął 73, a 46 ramek nie miało dopasowania. Precyzja 0,749, czułość 0,652, F1 0,697. AP50 0,696, AP50–95 0,372.

| Trafienie | Pominięcie |
| --- | --- |
| ![Trafnie zaznaczona wada](results/hit.jpg) | ![Przeoczona wada](results/miss.jpg) |

Błękitny obrys pochodzi z adnotacji SSDA, żółty dodał detektor. Zdjęcia z testu pochodzą ze zbioru Bui Ngoc Han Nguyen, [CC BY 4.0](https://doi.org/10.5281/zenodo.10957715).

Każde zdjęcie SSDA ma co najmniej jedną adnotację. Nie wiemy, ile zdrowych sztuk sorter odsunąłby przez pomyłkę. Model nie rozróżnia przyczyn zmian ani nie ocenia przydatności do spożycia. Boczny tor oznacza oddzielenie partii do dalszej oceny. Do decyzji o wyrzuceniu owocu potrzeba innych etykiet.

## Pokaz w przeglądarce

Pobierz projekt i w głównym katalogu uruchom serwer. Gotowe wagi są w `web/apple.onnx`. Przeglądarka pobierze ONNX Runtime Web z CDN. Zdjęcia i filmy przetwarza lokalnie.

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Otwórz [localhost:8000](http://127.0.0.1:8000). Do pokazu bez internetu zbuduj wcześniej pojedynczy plik poleceniem `python3 scripts/offline.py`. Przy pierwszej kompilacji potrzebne są npm i dostęp do sieci. Potem otwórz `output/FreshCheck.html` bezpośrednio w Chrome.

1. W **Inspekcji** wybierz przykład walidacyjny. Zmień próg i zapisz ramki do CSV. Współrzędne lewego górnego rogu oraz wymiary są ułamkami szerokości i wysokości obrazu.
2. Dodaj osiem ponumerowanych zdjęć **tego samego jabłka** albo film obejmujący jeden równomierny obrót. Aplikacja wybiera środek każdego z ośmiu przedziałów czasu. Nie sprawdza obecności jabłka ani kompletności obrotu.
3. Kliknij **Na przenośnik**. Sorter dostaje maksymalny wynik z każdego kadru niezależnie od progu wyświetlania. Wartości poniżej 5% traktuje jak zero. Przy dwóch wynikach od 70% włącznie odsuwa jabłko. Gdy wszystkie są poniżej 30%, przepuszcza je. Pozostałe sztuki kieruje do kontroli.
4. Zmień próg odseparowania i powtórz przejazd. **Seria demo** korzysta z przykładowych liczb. Przejazd po wczytaniu plików odtwarza rzeczywiste wyniki sieci.

## Trzy eksperymenty

Wspólna baza to YOLO11n z gotowymi wagami, wejście 640 × 640, AdamW, lr0 = 0,001, batch 8 i 12 epok. Każdy wariant ma trzy powtórzenia z ziarnami 42, 43 i 44. Wszyscy korzystają z jednego podziału danych.

| Zakres pracy | Zmiana względem bazy | Co sprawdzamy |
| --- | --- | --- |
| Augmentacja | Jasność HSV V 0,3 i odbicie poziome z prawdopodobieństwem 0,5 | F1 po przyciemnieniu walidacji o 25% |
| Transfer wiedzy | Losowe wagi początkowe | Czy gotowe wagi pomagają przy krótkim treningu? |
| Rozdzielczość | Wejście 960 × 960 | Czułość dla ramek o krótszym boku poniżej 42,5 px i czas obliczeń |

Wstępna granica 32 px nie objęła żadnej ramki walidacyjnej. Do analizy drobnych zmian przyjęliśmy 42,5 px, czyli zaokrąglony pierwszy kwartyl krótszego boku ramki ze zbioru treningowego.

| Wariant | mAP50 | mAP50–95 |
| --- | ---: | ---: |
| Bazowy | 0,778 ± 0,000 | 0,402 ± 0,002 |
| Jasność i odbicie | 0,806 ± 0,011 | 0,429 ± 0,008 |
| Od zera | 0,714 ± 0,013 | 0,353 ± 0,012 |
| Większy obraz | 0,774 ± 0,017 | 0,409 ± 0,009 |

Najlepszy wynik walidacyjny uzyskał wariant **jasność i odbicie**. Względem bazy średnia mAP50–95 wzrosła o 2,72 p.p. Zwiększenie rozdzielczości i zmianę augmentacji sprawdzaliśmy osobno.

![Średnia strata lokalizacji i mAP50–95 z trzech treningów](results/curves.png)

Dla każdego treningu bierzemy epokę o najwyższej walidacyjnej mAP50–95. Porównujemy średnie z trzech powtórzeń i pokazujemy odchylenie standardowe z próby. Do aplikacji wybieramy środkowy wynik zwycięskiej grupy. Próg detekcji maksymalizuje F1 na walidacji. Przy remisie wybieramy niższy próg.

Walidację podczas treningu liczy Ultralytics. Test dotyczy wyeksportowanego modelu ONNX. Skrypt zachowuje wyniki od 0,001, usuwa powtórzenia przez NMS z IoU 0,70 i dopasowuje ramki malejąco według wyniku. Każda adnotacja może zostać użyta raz. AP liczymy w 101 punktach czułości. Przeglądarka i Pillow mogą nieznacznie różnić się przy skalowaniu obrazu.

[Historia epok](results/history.csv) · [Próby ze zmianą światła](results/robustness.csv) · [Wybór progu](results/thresholds.csv) · [Wyniki testu](results/metrics.json)

## Dane i dalsze próby

SSDA obejmuje 710 zdjęć Fuji z 1512 ramkami. Łączymy obie etykiety źródłowe w klasę `wada_powierzchni`. Zdjęcia oddalone od poprzedniego o najwyżej sekundę trafiają do wspólnej grupy. To przybliżenie, bo nie znamy identyfikatorów owoców. [Manifest](docs/manifest.csv) zawiera podział na 495 zdjęć treningowych, 110 walidacyjnych i 105 testowych.

Na zdjęciach z Mendeley detektor pokazał przynajmniej jedną ramkę na 129 z 200 zdjęć świeżych jabłek i 146 z 200 zdjęć zgniłych. To inny rodzaj danych. Etykieta opisuje cały owoc, więc tych wskazań nie można rozliczyć jako trafień w konkretne miejsca.

Żeby sprawdzić, czy obracanie pomaga, trzeba nagrać zdrowe i uszkodzone jabłka na tej samej linii. Dla każdej sztuki porównamy pierwszy kadr z ośmioma przy podobnym odsetku błędnie odsuniętych zdrowych owoców. Osobno policzymy przeoczenia i liczbę kontroli ręcznych. Bez tego testu progi sortera pozostają założeniem demonstracji.

## Odtworzenie wyników

Próby wykonano na Apple M1 Max z MPS, Pythonem 3.12, PyTorch 2.15.0 i Ultralytics 8.4.235. Do pobrania danych potrzebne są Git i curl. Do samego przeglądania wyników nie trzeba uruchamiać treningów.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/prepare.py
python scripts/check.py
python scripts/apples.py --clean
python scripts/gradient.py
PYTHONPATH=scripts python -m unittest discover -s tests
python scripts/experiments.py
python scripts/robustness.py
python scripts/evaluate.py
python scripts/report.py
python scripts/guide.py
```

Skrypt `experiments.py` pomija ukończone treningi. Niepełny katalog przenieś przed ponownym uruchomieniem. Na innym sprzęcie wyniki mogą się nieco różnić. Skrypty oceny i raportu nadpisują lokalną kopię modelu, wyniki i PDF. Do budowy PDF potrzebny jest Arial na macOS lub DejaVu Sans na Linuksie. Opcjonalnie `python scripts/package.py` tworzy przenośny zbiór YOLO.

## Źródła

Kod i model udostępniono na [AGPL-3.0](LICENSE). Projekt używa [YOLO11](https://docs.ultralytics.com/models/yolo11/) i [ONNX Runtime Web](docs/ONNX-LICENSE.txt). Zdjęcia mają odrębne [licencje i autorstwo](docs/SOURCES.md). Przy przygotowaniu kodu, testów i materiałów do nauki korzystano z pomocy AI.
