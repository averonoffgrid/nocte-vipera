# R2 EVT — weryfikacja 31.12.2026

| Weryfikacja | Wynik |
|---|---|
| KiCad 10 ERC | 0 błędów, 0 ostrzeżeń |
| KiCad DRC + parity | 0 błędów, 0 niepołączonych padów, 0 błędów footprint/netlist; 2 ostrzeżenia nadruku footprintu U1 przy krawędzi wystającej anteny |
| Gerber/drill | eksport 11 warstw/past/obrysu, osobne PTH i NPTH, ZIP poprawny |
| ESPHome 2026.12.3, ESP-IDF 6.1.1 | config oraz pełna kompilacja PASS |
| RAM / flash | 135043/341760 B (39,5%); 773963/3932160 B (19,7% partycji aplikacji) |
| Test detektora C++ | PASS: rozdzielenie dwóch plam, strefy, osoba pozostająca nieruchomo |
| Karta HA | node --check PASS; test na działającym HA nie wykonany |
| OpenSCAD | eksport binarnych STL, sprawdzenie wymiarów i liczby trójkątów |

**Bramka przed zamówieniem:** potwierdź przez DFM producenta obrys, orientację i footprint fizycznego U2/U3, wysokość komponentów i zaopatrzenie. DRC nie sprawdza poprawności mechanicznej ani funkcjonalnej.

**Pierwsze 5 sztuk:** najpierw 1 szt. zmontować i zbadać. Bez podłączania sieci 230 V.
- Zasilanie 12 V oraz 24 V, 3,3 V przy TX Wi-Fi i pracy matrycy; oscyloskopem sprawdzić spadek, ripple, start, polaryzację, prąd rozruchu, temperaturę przetwornicy. Powtórzyć w kasecie po 30–60 min.
- I²C skan 0x33, status i pełne ramki MLX, wartości temperatury na jednorodnym tle i przy poruszaniu dłonią; kontrola po utracie I²C i Wi-Fi.
- Kalibracja na pustym tle, osoba stojąca/siedząca/śpiąca przez co najmniej 15–30 min, osoby w sąsiednich strefach, słońce/grzejnik/zwierzęta/ogrzewana podłoga. Zmierzyć rzeczywistą jakość oraz fałszywe wzbudzenia. Dopasować threshold i min_blob.
- Optyka: porównać pole w otwartej płytce z deklem założonym; jeśli naroża tracą kontrast, skorygować aperturę i wysokość U2. Matryca ma nominalne 110×75°, nie oznacza to zasięgu gwarantowanego dla osoby.
- RF: przetestować RSSI, utratę pakietów, OTA z pokrywą i stalowymi wkładkami, w docelowym materiale sufitu i bez sufitu; antena nie powinna znajdować się blisko metalu/uzbrojenia.
- HA: dodać urządzenie, sprawdzić poprawność 768 wartości, zapisać strefy, restart i zachowanie NVS, obrót mapy, niezależność stref oraz status data_valid. Sprawdzić zanik HA/łączności i powrót.
- Mechanika: sprawdzić tolerancje obudowy, zaczepy, głębokość 25 mm, siłę magnesów i asekurację; wydruk nie ma kwalifikacji do użycia w budynku.
- Dalsze: odporność EMC, ESD, termika, bezpieczeństwo i wymogi zgodności przed sprzedażą. Prototyp nie jest certyfikowany.
