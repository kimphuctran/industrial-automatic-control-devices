# Practicum industriële besturing

[English](en.md) · [Français](fr.md) · [Nederlands](nl.md) · [Tiếng Việt](vi.md)

## Geschiedenis van het vak

Kim Phuc Tran schreef de eerste versie van het leerboek in **2012** en doceerde het vak in **2013**. Van **2014 tot en met 2018** herzag en voltooide hij het lesmateriaal. In **2026** werkte hij de voorbeelden en literatuurverwijzingen bij, redigeerde hij de Engelse tekst en publiceerde hij deze editie. Nieuw in deze editie zijn het overzicht van verbonden apparatuur en de oefeningen over industriële AI. Deze repository bevat de bijbehorende Pythonpractica.

[Lees het Engelstalige leerboek online](https://cdn.jsdelivr.net/gh/kimphuctran/industrial-automatic-control-devices@4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Download de pdf](https://raw.githubusercontent.com/kimphuctran/industrial-automatic-control-devices/4f34713886025d76200b4a82cce46c6e44355c11/textbook/Industrial_Automatic_Control_Devices.pdf) · [Geïllustreerde studiegids in het Engels](../textbook/COURSE.md)

Voer vanuit de hoofdmap `python -m device_labs all --out results` uit. Open de CSV-bestanden en `results/summary.json`. De CSV-bestanden gebruiken een komma als veldscheidingsteken en een punt als decimaalteken. Lever per proef een gemarkeerd fragment van de meetgegevens, een voorspelling, de uitkomst van een gewijzigde proef en een beperking van de meting in. De toleranties en tijden zijn specificaties voor deze simulatie.

## 1. Een weegzender kalibreren

Een zender voor 0–20 kg geeft nominaal 4–20 mA af. Bepaal met vijf referentiemassa's de stroom als lineaire functie van de massa. Gebruik de omgekeerde functie om stroom naar massa om te rekenen. Zoek in `calibration.csv` de vier onafhankelijke controlemassa's (2, 7, 13 en 18 kg). Bereken daarvoor de grootste absolute afwijking met de nominale en de gecorrigeerde schaal. De uitkomsten zijn 0,1375 en 0,01011 kg bij een acceptatiegrens van 0,05 kg.

```sh
python -m device_labs calibration --span-shift-pct 1 --out results/drift
```

Na kalibratie verandert de gevoeligheid met 1 %. De maximale gecorrigeerde afwijking wordt 0,16989 kg. Welke controlemassa geeft deze afwijking? Leg uit waarom een tweede berekening op dezelfde kalibratiepunten de verandering niet aan het licht brengt. Welke extra meetreeks zou hysterese zichtbaar kunnen maken?

## 2. Een wissel per PLC-scan volgen

Een bekrachtigde spoel laat de cilinder uitschuiven. Een veer verzorgt de terugloop. Elke rij van `sequence.csv` bevat de ingelezen signalen en de daaruit berekende toestand en uitgang. De besturing begint in HOLD. Met geldige signalen en de cilinder in de beginstand leidt een opgaande resetflank naar STOPPED. Een afzonderlijke startflank brengt de besturing in READY. Tegenstrijdige eindstandsignalen, ongeldige meetgegevens of verlies van de bedrijfsvergunning brengen haar terug naar HOLD.

```sh
python -m device_labs sequence --scenario nominal --out results/nominal
python -m device_labs sequence --scenario jam --out results/jam
```

Bij normaal bedrijf komt op 40 ms een product aan, op 60 ms wordt de uitgaande eindstand bereikt en op 90 ms is de cilinder weer ingetrokken. Bij blokkering ontbreekt de bevestiging gedurende de toegestane 80 ms. Zoek de eerste scan waarin de uitgang afvalt. In de standaardproef arriveert op 110 ms een verouderd bericht. Leg uit waarom een vers bericht op 120 ms de installatie niet opnieuw start en waarom READY pas op 180 ms terugkeert.

## 3. Verzadiging en hersteltijd van een aandrijving

De gesimuleerde motor haalt bij volle uitsturing 240 omw/min. De tijdconstante bedraagt 0,60 s. Beide PI-regelaars bemonsteren om de 0,05 s. De gewenste snelheid gaat op 2 s van 140 naar 320 omw/min en op 5 s naar 120 omw/min. Voorwaardelijke integratie blokkeert een integratiestap die de verzadiging zou versterken. Vergelijk in `speed.csv` de integraalterm en de uitsturing van beide regelaars op 5 s.

Gebruik de snelheden aan het einde van elke stap om vanaf 5 s de absolute fout maal de stapduur op te tellen. De uitkomst is 26,81 (omw/min)·s met voorwaardelijke integratie en 301,64 met gewone PI-regeling. De tijd waarna de snelheid tot het einde van de proef binnen ±3 omw/min blijft, bedraagt respectievelijk 1,45 en 3,20 s.

```sh
python -m device_labs speed --high-rpm 180 --out results/reachable
```

Beide regelaars hebben nu 1,20 s nodig. Verklaar het verschil met de vorige proef aan de hand van de tijd in verzadiging. Welke elektrische gegevens ontbreken om de werkelijke motorstroom te voorspellen?

## 4. Datakwaliteit en conditiebewaking onderscheiden

Een referentiemodel voorspelt de motorstroom uit massa en toerental. Neem voor de eerste 20 gezonde monsters het grootste absolute residu en tel daar 0,06 A bij op. De grens wordt 0,09499 A. Beoordeel daarna 70 afzonderlijke berichten. Van 50 tot en met 69 s wordt op de brontijd een afwijking van 0,50 A toegevoegd. Twee opeenvolgende geldige monsters boven de absolute grens activeren het conditiealarm. Een ongeldige kwaliteitscode, een toekomstige tijdstempel of een te oud bericht zet de teller terug op nul.

Zoek in `monitor.csv` het eerste alarm op 51 s, de oude berichten op 54 en 55 s en de eerste nieuwe meting op 56 s. De dekking is 64/70. Van de geldige monsters met een fout geven 14/17 alarm; bij gezond bedrijf zijn er 0/47 valse alarmen. De zes uitgesloten berichten geven een kwaliteitsalarm. Leg uit waarom deze breuken per monster geen schatting geven van het detectiepercentage per storing in een fabriek.

```sh
python -m device_labs monitor --age-limit-s 5 --out results/age5
```

De dekking stijgt naar 67/70. Benoem de drie overblijvende uitsluitingen. Onderbouw een werkelijke tijdslimiet vanuit de dynamiek van de installatie.

## 5. Acceptatieproef voor de sorteercel

In `capstone.csv` werken de weegschaal, aandrijving en cilinder samen met een stap van 10 ms. De gewenste snelheid bedraagt 140 omw/min. Een gemeten massa boven 12 kg geeft bij aankomst een sorteerverzoek als de snelheid binnen ±3 omw/min van de gewenste waarde ligt. De vier producten wegen 8, 14, 16 en 17,5 kg. In de nominale proef worden drie sorteercycli voltooid.

Tijdens het uitschuiven voor het derde product arriveert op 4210 ms een positiebericht van 40 ms oud. De grens bedraagt 30 ms. De uitgang valt diezelfde scan af. Verse metingen laten de besturing in HOLD. Een reset op 4500 ms en een afzonderlijke start op 4600 ms herstellen de werking. In deze proef worden twee sorteercycli voltooid. De bestemming van het derde product blijft onzeker.

```sh
python -m device_labs capstone --fault-age-ms 30 --out results/boundary
```

Een bericht van precies 30 ms wordt toegelaten. Deze gewijzigde foutproef toont de vereiste uitschakeling niet aan, terwijl de nominale proef slaagt. Maak een acceptatietabel met per vereiste het tijdstip, signaal en oordeel. Stel een onafhankelijke meting voor om de productbestemming te bevestigen. Beoordeling op 10 punten: kalibratie en eenheden (2), scanvolgorde (2), aandrijfgedrag (2), noemers bij de alarmering (2) en reproduceerbaar acceptatiebewijs (2).

## Van PLC tot voorspellend onderhoud

De [uitbreiding bij hoofdstuk 10](../extension/EDGE.md) sluit aan bij het doctoraatsonderzoek van Le Hoang Nguyen. Werkt een alarmdrempel die op twee transportbanden is afgesteld ook op een derde? Vergelijk die drempel met een lokaal gekalibreerde drempel. Tel de valse alarmen per uur normaal bedrijf met geldige meetgegevens. Verklaar de bijdragen van motorstroom en trillingen op seconde 1252. Ga na wanneer het systeem de storing op machine 0 mist.

De [tweede oefening](../extension/EDGE.md#6-when-should-the-detector-adapt) sluit aan bij het doctoraatsonderzoek van Viet Hieu Tran. Waarom volgt er bij 1,910 A op seconde 1140 geen alarm en bij 1,810 A op seconde 1252 wel? Vergelijk de belasting en de trillingen. Wat moet je controleren voordat je het referentiemodel bijwerkt?

```sh
python -m extension.edge_conveyors
python -m extension.edge_conveyors --target 0
```

De CSV-bestanden bevatten gesimuleerde waarden. Gebruik de [meetgegevens van de drie proefopstellingen](https://doi.org/10.57745/OHCU8G) van Le Hoang Nguyen, Kim Duc Tran, Sebastien Thomassey en Kim Phuc Tran voor de afzonderlijke onderzoeksopdracht.

## Apparatenatlas en practica industriële AI

De Engelse editie telt 13 hoofdstukken, vier bijlagen en 31 figuren. Kies twee instrumenten uit de [inventaris van 35 apparaatfamilies](../atlas/devices.csv) en stel voor elk een onafhankelijke controle voor. Voer `python atlas/replay.py` uit om de filterbeslissingen te reconstrueren. Vergelijk vervolgens met `python extension/industrial_ai.py --out results/industrial_ai` de fouten in textielrollen per vestiging. [Filterproef](../atlas/replay.py) · [Textielpracticum](../extension/INDUSTRIAL_AI.md) · [Onderzoek met drie transportbanden](../extension/EDGE.md)

[Zoeken in de offline atlas](../atlas/index.html)

[Cameragestuurd grijpen: kalibratie, bandverplaatsing en sluittijd](../extension/VISION_PICK.md)

## Een PLC programmeren met Python en C++

Na 70 ms weegt het pakket precies 1 kg, maar de meting is als ongeldig gemarkeerd. Voorspel de beslissing en speel de veertien cycli opnieuw af. Zoek in de Python-code voor Revolution Pi waar de ingangen worden gelezen en in de C++-code voor Arduino Opta hoe de twee indicatielampjes worden aangestuurd.

[Een PLC programmeren met Python en C++](../extension/plc_programming/README.md)
