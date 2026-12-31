# Montaż PCB i mechaniki

## PCB oraz montaż u producenta

PCB 50 × 46,25 mm (profil koła Ø50 ze ścięciem); 4 warstwy FR-4 1,0 mm, zewnętrzna i wewnętrzna miedź 1 oz, HASL lead-free (opcjonalnie ENIG), zielona maska/biały nadruk, via 0,30 mm nominalnie. Zamów prototyp i zweryfikuj DFM. Gerber obejmuje 4 warstwy miedzi, obie maski, oba nadruki, pastę i obrys, osobne PTH/NPTH.
U1 (ESP32-S3-MINI-1-N8) ma identyczną geometrię obudowy do użytego footprintu KiCad ESP32-S2-MINI-1; pinout projektu jest S3. Nie zamieniać U1 na S2 ani wersję 4 MB.
U2 to fabryczny MLX90640ESF-BAA-000-TU; nie BAB (55° × 35°). Nie nakładać topnika na okno optyczne; montaż THT selektywnie/ręcznie, zgodnie z wymaganiami producenta. Widok od góry: wypust oprawy w kierunku anteny, pin 1 SDA górny lewy, 2 VDD dolny lewy, 3 GND dolny prawy, 4 SCL górny prawy. Piny 1 i 4 są po stronie wypustu. Prosimy producenta o sprawdzenie fizycznego footprintu i orientacji przed montażem pierwszej sztuki.
U3 RECOM R-78K3.3-1.0 na **spodzie**, pin 1 VIN_PROT, 2 GND, 3 3V3. C1 na spodzie — polaryzacja.
15 elementów SMT, 2 THT; 13 unikalnych MPN. Pick-and-place zawiera tylko SMT, w układzie współrzędnych KiCad (mm, widok góry, Y ujemny); oba THT według rysunku i padów. J1 to pola przewodów, TP1–TP6 pola pogo, H1/H2 otwory; bez montowanych elementów. J1: przylutować czerwony + i czarny GND od spodu; odciążyć kabel w kasecie. F1 nie zastępuje odpowiedniego zabezpieczenia zasilacza. Nie zasilać TP6.
W przypadku niedostępności elementu pasywnego uzgodnić równoważnik (wartość, napięcie, dielektryk i obudowa). Bez zamiany MLX, ESP lub RECOM bez akceptacji. Brak wersji produkcyjnie zakwalifikowanej.

## Obudowa

- Kaseta: Ø58,6 mm korpus, Ø60 mm kołnierz, 25 mm całkowita głębokość; wkręty M2 do PCB (2 szt., długość 4–5 mm po sprawdzeniu pilotów). Wydruk z podparciem pod półkami magnetycznymi, kontrola otworów i wymiary po druku, ewentualnie rozwiercić ręcznie bez PCB.
- Dekiel Ø56,7 mm, powierzchnia 1,5 mm; otwór optyczny stożkowy Ø10,4–11,2 mm. Obudowa TO-39 ok. Ø9,3 × 5,7 mm. Docelowo jej okno niemal licuje z powierzchnią (nominalnie płaszczyzna sensora z=24,7 mm, dekiel z=25 mm); dobrać wysokość lutowania, tolerancję i ewentualnie powiększyć aperturę w próbie optycznej. Nie zasłaniać soczewki zwykłym szkłem, akrylem, PETG, farbą lub folią — nie są odpowiednim oknem dalekiej podczerwieni.
- 3 magnesy neodymowe Ø5 × 2 mm przyklejone w dekielku (kieszenie), 3 podkładki stalowe Ø6 × 0,8 mm w kasecie. Nie opierać przytrzymania wyłącznie na kleju: zabezpieczyć magnesy przed wypadnięciem, dodać linkę asekuracyjną między oczkami. Sprawdzić siłę mocowania na suficie i serwisowanie.
- Materiał prototypowy PETG, np. ROSA naturalny/biały. Wybór materiału do produktu końcowego pod kątem palności i zgodności instalacyjnej wymaga niezależnego sprawdzenia; deklaracja filamentu nie certyfikuje wydruku.
- Otwór Ø60 musi mieć miejsce na kołnierz (reces 0,8 mm lub wyrównanie tynkiem) i wystarczający zapas na prowadzenie przewodów. Płaszczyzna dekla jest nominalnie zlicowana z kołnierzem; zostaje niewielka szczelina serwisowa i widoczna optyka.
- Alternatywa handlowa **Debflex 718604 D67/P30** (otwór 67, głębokość 30 mm; wymiary zewnętrzne z kołnierzem 71,5 × 71 × 30 mm). Adapter 67 jest koncepcją geometryczną, sprawdzić rzeczywistą przestrzeń wewnętrzną, łapy/śruby i mocowanie. Nie wpychać na siłę; nie potwierdzono fizycznego pasowania. Możliwa też puszka Legrand Batibox 080131 30 mm po pomiarze. Kaseta Ø60 jest wariantem dedykowanym do wnęki, nie certyfikowaną puszką elektryczną.
- Nie wiercić w konstrukcyjnym stropie bez weryfikacji położenia uzbrojenia i zgody osoby odpowiedzialnej za konstrukcję. Tylko obwód SELV z separowanym zasilaczem; nie prowadzić w tej samej kasecie 230 V. Nie stosować kasety jako puszki 230 V. W przewidzianej wnęce zapewnić odciążenie przewodu i mechaniczne zatrzymanie urządzenia.

## Materiały mechaniczne poza BOM

1 kaseta, 1 dekiel, opcjonalny adapter, 2 wkręty M2, 3 magnesy 5×2 mm, 3 podkładki stalowe 6×0,8 mm, linka asekuracyjna, przewód 2×0,25–0,5 mm² z odciążeniem. Przed seryjnym montażem sprawdzić pasowanie, RF i odporność termiczną.
