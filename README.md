# AirQualityApp

AirQualityApp er en NiceGUI app, som henter live luftkvalitetsdata fra
[Open-Meteo](https://open-meteo.com/en/docs/air-quality-api), som er gratis at bruge. Appen har to sider: en til prognose og en til historik, hvor man kan følge med i CO2, European AQI og NO2 for seks forskellige byer i Europa.


## Skærmbillede

![AirQualityApp prognoseside](docs/app-screenshot.png)

## Hvad appen kan

I appen kan man vælge mellem seks byer, København, Aarhus, Odense, Kyiv, Prag og Sevilla, og man kan skifte mellem at se tal for CO2, European AQI og NO2. På prognosesiden bliver data vist både som en plotly graf og en tabel, og på historiksiden kan man selv vælge, om man vil se tal for 1, 7, 30 eller 92 dage tilbage. 

Appen husker også den by og den parameter, man sidst havde valgt, og så kan man gemme sine favoritbyer som knapper, så man hurtigt kan trykke på dem eller fjerne dem igen. Alt det her bliver gemt lokalt. Mens appen venter på svar fra APIet, viser den en lille spinner, og hvis nettet ryger eller APIet laver en fejl, kommer der en fejlbesked i stedet for, at det hele bare crasher.

## Installation

For at køre appen skal du først have installeret Python 3.10 eller en nyere version. Efter det, åbner du bare terminalen i  rodmappen og opretter og aktiverer et virtuelt miljø sådan her:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Installer requirements:

```powershell
python -m pip install -r requirements.txt
```

*Hvis alt er allerede installeret korrekt, kan du springe det over.*

## Start appen

Fra projektets rodmappe:

```powershell
cd src
python -m air_app.main
```

Så åbnes der adressen, som er vist i terminalen, normlalt `http://localhost:8080`.
Det er vigitgt, at internettet er der, fordi luftkvalitetsdataene hentes live fra
Open-Meteo.

## Struktur

```text
src/air_app/
  main.py                 # Appens entrypoint og navigation
  models/
    models.py             # Byer og parametre
    services.py           # API kald
    repository.py         # Gemte præferencer
  views/
    forecast.py           # Prognosesidens UI
    forecast_viewmodel.py # Prognosesidens state
    history.py            # Historiksidens UI
    history_viewmodel.py  # Historiksidens state
```

## Refleksion

### Hvordan valg af by kører gennem View, ViewModel og Model

Når man som bruger vælger en ny by i dropdownmenu i forecast.py, så kalder ui.select en callback i mit View, som egentlig bare sender valget videre til ForecastViewModel.change_station(). Det er så ViewModelen, der tager over, den opdaterer state.station og få PreferencesRepository til at gemme det nye valg, så appen kan huske det til næste gang. Efter det, sætter den API kald i gang via fetch_air_quality() i models/services.py, hvor den bruger koordinaterne fra STATIONS i modellen. Når svaret kommer tilbage fra nettet, bliver det lagt ind i state.data, og så sørger min refreshable funktion for, at grafen og tabellen bliver tegnet op på ny med de rigtige tal. Historiksiden fungerer egentlig på præcis samme måde, bare hvor det er HistoryViewModel, der styrer det.

```text
ui.select -> View -> ViewModel.change_station()
          -> PreferencesRepository (gem valget)
          -> Model/services.py -> Open-Meteo API
          -> DataFrame i ViewModel.state.data
          -> refreshable graf og tabel i View
```

### Single source of truth

Jeg har prøvet at samle hele den aktive tilstand et sted for hver side i deres egen ViewModel state, og så ligger de ting, der skal huskes over tid, samlet i repository. For eksempel holder ForecastState styr på både hvilken by og parameter der er valgt, selve dataene, om der er sket en fejl, og om appen er i gang med at loade. Grunden til, at det er ret vigtigt, er, at hvis de oplysninger lå ud over det hele, kunne man hurtigt ende i en situation, hvor grafen viser København, mens dropdownen stadig står på Aarhus, eller hvor gamle data bare bliver hængende på skærmen, efter man har skiftet by. Når alt ligger et sted, er det meget nemmere at være sikker på, at skærmen passer sammen, og det gør det også noget lettere at finde fejlene, hvis der er noget, der driller.

### Fejlhåndtering

Nede i serviceslaget bruger jeg raise_for_status(), en timeout på 10 sekunder og try/except, så jeg fanger det med det samme, hvis API svarer med en fejl, svarer forkert (forkerte format) eller bare ikke svarer. I ViewModelen fanger jeg også fejlene i en try/except, og når der sker noget, sørger jeg for at rydde de gamle data og lægge en besked ind i state.error_message, som faktisk er forståelig for dem, der bruger appen. Oppe i Viewet tjekker jeg altid fejlen først, så man får vist fejlbeskeden i stedet for en tom eller forkert graf. Hvis APIet bare sender et tomt svar tilbage, viser jeg en besked om, at der ikke er nogen data. Og det gode er selfølgeligt, at man bare kan vælge en ny by eller parameter for at prøve igen, uden at man skal genstarte hele appen.

### Valg af UI

Jeg har valgt en menu i venstre side til de to sider, fordi jeg synes, det er godt, at man hele tiden kan se, hvor man er, og hurtigt hoppe frem og tilbage. Til byer, parametre og antal dage bruger jeg ui.select, fordi der jo kun er et begrænset antal valgmuligheder, og så giver en dropdown bare bedst mening. At jeg bruger refreshable til grafen og tabellen betyder, at jeg kun behøver opdatere den del af siden, der faktisk ændrer sig. Til sidst har jeg lavet favoritterne som knapper, så man kan klikke direkte på en by i stedet for at skulle åbne dropdown menuen hver gang. (Nogle af de ting var et krav i opgaven, men jeg synes også selv, at det giver mening.)

### Hvad ville jeg ændre, hvis jeg lavede det forfra

Hvis jeg skulle starte helt forfra i dag, ville jeg nok lave en fælles BaseState eller en mere generel funktion til at loade data helt fra starten. Som det er nu, er der lidt gentagelse mellem ViewModel til prognose og den til historik, som man godt kunne have fjernet. Og jeg vil også have comittet efter hvert trin, som jeg lavede, i stedet for at lave det hele først og så comitte det hele på en gang. Det ville gøre det nemmere at gå tilbage og se, hvordan appen blev bygget op trin for trin, og nemmere for læreren at følge med. Jeg vil nok også have lavet resterende Ekstra krav, der var.
