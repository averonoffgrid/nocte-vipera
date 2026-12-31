# Uruchomienie Vipera R2 / ESPHome

## Firmware

Wymagany ESPHome >= 2026.12.0 (sprawdzony 2026.12.3). Zainstaluj zgodnie z dokumentacją ESPHome. W katalogu firmware:

```bash
cp secrets.example.yaml secrets.yaml
# wpisz SSID, hasło, losowy klucz API 32 bajty base64, hasło OTA
python3 -c 'import secrets,base64; print(base64.b64encode(secrets.token_bytes(32)).decode())'
esphome config vipera.yaml
esphome compile vipera.yaml
esphome run vipera.yaml --device /dev/cu.usbserial-XXXX
```

Użyj adaptera USB–UART **3,3 V**. TP1 GND, TP2 TX urządzenia → RX adaptera, TP3 RX urządzenia ← TX adaptera, TP4 EN/reset, TP5 GPIO0/BOOT, TP6 pomiar 3V3 (nie zasilać). Zasil J1 napięciem 12 V SELV z ograniczeniem prądu początkowo 0,3 A. Aby wejść do bootloadera połącz TP5 z GND, chwilowo TP4 z GND, zwolnij TP4, potem TP5. Po wgraniu reset EN. Nie łączyć 5 V UART ani zasilania adaptera. Do testu devkitem można użyć USB devkitu i oddzielnego bezpiecznego zasilania 3,3 V samego MLX zgodnie z dokumentacją (masa wspólna). I²C GPIO4 SDA, GPIO5 SCL, pull-up 2,2 kΩ do 3,3 V, 100 nF + 10 µF przy czujniku; adres 0x33. Pierwsze uruchomienie z logami.

## Home Assistant

1. Integracja ESPHome → dodaj urządzenie po IP lub mDNS i podaj klucz szyfrowania. Native API bez MQTT; wyłączony restart przy braku HA/Wi-Fi. Czujnik analizuje klatki na urządzeniu, nie wysyła strumienia bez żądania.
2. Skopiuj `home-assistant/vipera-zone-card.js` do katalogu HA `/config/www/`.
3. Ustawienia → Panele → Zasoby; dodaj `/local/vipera-zone-card.js` jako moduł JavaScript (w razie potrzeby włącz tryb zaawansowany użytkownika). Odśwież przeglądarkę.
4. W panelu dodaj kartę manual (YAML):
```yaml
type: custom:vipera-zone-card
device: nocte_vipera
```
   Nazwa `device` jest prefiksem akcji ESPHome. Gdy zmienisz podstawowy `device_name`, sprawdź nazwę akcji w Narzędziach deweloperskich HA → Akcje i dostosuj prefiks (zwykle myślnik zamienia się w podkreślenie).

5. Po rozgrzaniu w pustym pomieszczeniu kliknij kalibrację pustego pola; zebranie 12 pełnych klatek potrwa ok. 6 s, nie wchodź w pole widzenia. Karta pokazuje stan ważności danych; skalę kolorów w °C. Obrót 0/90/180/270° zmienia orientację wyświetlania. Wybierz slot, narysuj prostokąt, nadaj nazwę i zapisz. Sloty 1–16 mapują się do Zone 01–16. Nazwa własna jest przechowywana w czujniku, encję HA można oddzielnie przemianować w ustawieniach encji. Strefa może przecinać inną strefę; obie mogą być aktywne.
6. Automatyzacje: użyj encji strefy, ale warunek `Thermal Data Valid` musi być ON. Jeżeli czujnik utraci dane, nie traktuj OFF strefy jako pewnej informacji o nieobecności. Użyj dodatkowych ograniczeń czasowych zgodnie z potrzebami.

Algorytm: dwie sparowane podstrony chess tworzą pełne 768 wartości, 4 Hz podstron (około 2 pełne mapy/s). Tło każdego piksela, próg 2,5°C, spójne obszary ≥4 px, opóźnienie włączenia 300 ms, wyłączenia 4 s; adaptacja tła nie wchłania aktywnych obszarów. Czujnik odrzuca utracone/nieświeże dane. Detekcja nie jest identyfikacją ani dokładnym liczeniem ludzi. Kalibracja bazowa pustego pomieszczenia oraz konfiguracja stref są zapisywane w NVS; adaptacja tła pomiędzy zapisami odbywa się w RAM. Po przeniesieniu urządzenia lub zmianie warunków powtórz kalibrację. W pierwszych klatkach bez zapisanej kalibracji algorytm inicjuje tło — dlatego pierwsze uruchomienie wykonaj w pustym pomieszczeniu. Karta pobiera snapshot na żądanie z ESPHome API; działa z HA wspierającym akcje odpowiedzi ESPHome. Na razie nie HACS ani automatyczna instalacja. Nie wystawiać API do internetu.
