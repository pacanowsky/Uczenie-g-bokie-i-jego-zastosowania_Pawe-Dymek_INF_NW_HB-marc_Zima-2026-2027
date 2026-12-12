# Dane FreshCheck AI

- Bui Ngoc Han Nguyen, Surface Subtle Defects Apple (SSDA), v1.0, [Zenodo](https://doi.org/10.5281/zenodo.10957715), [repozytorium i wersja](https://github.com/nbngochan/Surface-Subtle-Defects-Apple/tree/71fc44fa3358e5cbc0a59d574d38762aaefd676b). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Zdjęcia w archiwum YOLO są oryginalne. Zmieniono podział na części, połączono identyfikatory źródłowe w jedną klasę, przycięto jedną ramkę do obrazu i zaokrąglono współrzędne. Miniatury w PDF i docs/ssda.jpg zawierają dodane obrysy. Numery źródłowe nie przesądzają o typie wady.
- Nusrat Sultana, Musfika Jahan, Mohammad Shorif Uddin (2022), [Fresh and Rotten Fruits Dataset for Machine-Based Evaluation of Fruit Quality, v1](https://doi.org/10.17632/bdd69gyhv8.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Wybrano wyłącznie oryginalne zdjęcia jabłek z dwóch folderów. Poza archiwum detekcji. SHA-256 źródłowego Original Image.zip wynosi f89d67d4c4b24810bcd8406db877db6b1ac9834cea0b0cb56d65acebe59e66ff.

## Użycie archiwum YOLO

Rozpakuj w nowym katalogu. Wskaż pełną ścieżkę do rozpakowanego data.yaml. Ścieżki images/train, images/val i images/test są względne wobec tego pliku. Zachowaj test do końcowej oceny. To dane do nauki lokalizacji skaz. Brakuje zdjęć zweryfikowanych jako zupełnie wolne od skaz i powiązanych serii ośmiu ujęć na jabłko.

Podział z ziarnem 42 opiera się na czasie zapisanym w nazwach plików. Kolejne zdjęcia oddalone o najwyżej jedną sekundę pozostają w tej samej grupie. manifest.csv podaje grupy, oryginalne i nowe przypisania, liczbę ramek łącznie oraz pochodzących z ID 0, skróty zdjęć i gotowych adnotacji. Pozostałe ramki pochodzą z ID 1.

Sześć plików w `web/samples` pochodzi z walidacji SSDA. W zestawieniu błędów w `results` i w PDF dodano kolorowe ramki do dwóch zdjęć testowych. Autor i licencja jak przy SSDA powyżej.
