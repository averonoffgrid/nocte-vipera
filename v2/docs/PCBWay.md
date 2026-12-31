# PCBWay — wycena prototypu, 31.12.2026

Kalkulator PCBWay: https://www.pcbway.com/orderonline.aspx

**Rzeczywista kalkulacja online** wykonana dla 5 pojedynczych płytek 50×47 mm, 4 warstwy, FR-4, 1,0 mm, 5/5 mil, min. otwór 0,3 mm, HASL bezołowiowy, obustronny montaż turnkey (bez wgrywania firmware i testów funkcjonalnych).

| Składnik | Kwota za 5 szt. |
|---|---:|
| PCB, 4–5 dni | 32,20 USD |
| Montaż (wyświetlona promocja, normalna cena 142,00 USD) | 29,00 USD |
| Wysyłka do Polski (Global Standard Shipping) | 9,49 USD |
| Wyświetlony rabat wysyłki | −9,49 USD |
| Razem w kalkulatorze **bez komponentów i podatków** | **61,20 USD** |

Cena producenta jest wstępna, a promocja i wysyłka mogą ulec zmianie. Do kalkulatora nie wgrano plików, nie wysłano zamówienia ani nie dokonano płatności. Rzeczywisty montaż wymaga wyceny na podstawie BOM, CPL i plików, z weryfikacją ręcznego THT. U2 powinien być zamawiany z autoryzowanego źródła.

**Szacunek kosztu materiałowego**: ok. 40–50 USD/szt. (matryca to najdroższa część). W dniu kalkulacji cena MLX BAA w DigiKey FR dla 5 szt. wynosiła około 31,07 EUR/szt. bez potwierdzenia aktualnej ceny w PCBWay. 
- 5 PCBA: orientacyjnie 261–311 USD z promocyjną ceną usługi i PCB, tj. ok. 52–62 USD/szt. bez VAT, opłat i ewentualnego transportu; bez promocji odpowiednio ok. 374–424 USD przed transportem.
- Koszt obudowy, akcesoriów, programowania, testów i montażu finalnego osobno.

## Pliki do zlecenia
- `hardware/manufacturing/Vipera_R2_PCBWay_Gerber.zip`
- `hardware/manufacturing/BOM.csv`
- `hardware/manufacturing/Placement.csv`
- `hardware/manufacturing/Vipera-schematic.pdf` oraz widoki PCB, instrukcja Assembly.md

W formularzu montażu: 13 pozycji unikalnych, 15 SMT, 2 THT, oba boki, bez J1/H/TP, bez zamienników kluczowych części, bez ładowania firmware. U1 antena celowo wystaje poza płytkę, U2 i U3 THT. Proszę o DFM, potwierdzenie montażu modułu U1 i precyzji footprintu U2 na pierwszym prototypie oraz pełną ofertę z kosztem komponentów, dostawą i ewentualnymi kosztami specjalnymi. PCBWay może rekomendować panel technologiczny dla płytki o boku poniżej 50 mm.
