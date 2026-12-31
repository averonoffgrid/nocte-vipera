# Nocte Vipera R2.0 — czujnik obecności termicznej (EVT)

**31 grudnia 2026 | prototyp inżynierski do pierwszej serii 5 sztuk.** Wersja odtwarza koncepcję Vipery z 2019 r. na platformie ESPHome. Stare źródła i dokumentacja pozostają bez zmian. Nowa konstrukcja nie została jeszcze uruchomiona na fizycznym PCB.

## Co zawiera R2

- **MLX90640ESF-BAA-000-TU** (32 × 24 = 768 elementów, 110° × 75°), surowy czujnik TO-39, bez płytki pośredniej.
- **ESP32-S3-MINI-1-N8** (15,4 × 20,5 × 2,4 mm, 8 MB flash, 2 rdzenie), natywne ESPHome; nie potrzeba bramki ani serwera MQTT.
- PCB czterowarstwowe, profil D o wymiarach 50 × 46,25 mm, 1,0 mm FR-4. Antena wystaje poza krawędź płytki. Dwa otwory M2. Zasilanie **12–24 V DC SELV**, 3,3 V/1 A z RECOM; bez połączenia z siecią 230 V.
- Obudowa drukowana Ø58,6 mm, głębokość 25 mm z kołnierzem Ø60 mm; zdejmowana osłona na 3 magnesy i zabezpieczenie mechaniczne. Opcjonalny adapter do puszki D67/P30.
- 16 niezależnych prostokątnych stref, obecność ogólna, diagnostyka ważności danych, kalibracja pustego pomieszczenia, mapa temperatur wyświetlana w Home Assistant. Granice stref zapisane we flash czujnika.

## Pliki

| Folder | Zawartość |
|---|---|
| [hardware](hardware/) | Kompletny edytowalny projekt KiCad 10, biblioteki lokalne, generator i routing |
| [hardware/manufacturing](hardware/manufacturing/) | PDF schematu, SVG przodu/tyłu, Gerber i otwory, BOM, pick-and-place, instrukcja PCBA |
| [firmware](firmware/) | Komponent ESPHome, konfiguracja YAML, kod Melexis, test detektora |
| [home-assistant](home-assistant/) | Karta Lovelace z mapą i wizualnym edytorem stref |
| [mechanical](mechanical/) | Projekt OpenSCAD i trzy STL do druku |
| [docs](docs/) | Instrukcja montażu, wdrożenia i kontrola prototypu oraz wycena PCBWay |

## Szybki start

1. Wgraj firmware według [instrukcji](docs/Home-Assistant.md). Najpierw możesz użyć ESP32-S3 devkit i samego MLX90640 na płytce testowej, zasilanego z 3,3 V, z podciąganiem I²C.
2. Dodaj urządzenie do integracji ESPHome w HA, zainstaluj kartę Lovelace.
3. Po montażu i ustaleniu temperatury urządzenia wykonaj kalibrację pustego pomieszczenia. Na mapie zaznacz prostokąty. Każdy jest przypisany do jednej z 16 encji Zone 01 … 16.
4. Przetestuj obecność osoby nieruchomej, ruch i rozdzielenie stref; dopiero wtedy uruchom automatyzacje.

## Stan weryfikacji

KiCad ERC 0 błędów; DRC 0 błędów, 0 niepołączonych padów i 2 ostrzeżenia o nadruku na krawędzi wystającej anteny. Sprawdzono zgodność schematu i PCB. ESPHome 2026.12.3: walidacja i pełna kompilacja zakończone sukcesem. Test jednostkowy detekcji na komputerze: PASS. Karta HA: kontrola składni JS OK. **Nie są to testy fizyczne ani kwalifikacja produkcyjna.** Wymagana próba termiczna, RF, optyki, zasilania i rzeczywisty test integracji HA. Patrz [plan walidacji](docs/Validation.md).

Przy wysokości 2,5 m geometryczny obszar na poziomie podłogi (oś optyczna prostopadła do niej) to ok. 7,14 × 3,84 m. Faktyczna detekcja człowieka zależy od jego wysokości, kontrastu cieplnego i położenia. Prostokąty pikselowe nie są automatycznie skalibrowane w metrach; obraz z szerokokątnej optyki może mieć zniekształcenia. Urządzenie nie jest czujnikiem bezpieczeństwa ani licznikiem osób.
