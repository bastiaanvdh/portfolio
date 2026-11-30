# Doelgroeptest: wie benaderen we, en werkte het?

Van 30.000 klanten naar een doelgroep met uitlegbare regels, een vaste controlegroep en een effectmeting met 95%-betrouwbaarheidsinterval. Gebouwd in BigQuery, met een dashboard in Data Studio (voorheen Looker Studio).

**Alle data is verzonnen.** Het effect van variant A heb ik zelf in de datagenerator gestopt. Dit project laat dus de methode zien, niet dat een campagne werkt.

[Lees de case](https://bastiaanvdh.github.io/portfolio/cases/doelgroeptest.html)

## De selectie

| Stap | Regel | Klanten over |
|---|---|---|
| 1 | Alle klanten | 30.000 |
| 2 | Toestemming | 28.803 |
| 3 | Hooguit 3 andere berichten in 7 dagen | 27.839 |
| 4 | Toont interesse (e-mail open of klik, zonder e-mailadres: bezoek) | 21.964 |
| 5 | Past in een segment (Sales of Inspiration) | 6.689 |

Dat is 23% van de klanten met toestemming. Het plafond van 30% is een maximum, geen doel.

![Funnel](../assets/doelgroeptest/1-funnel.png)
![Selectie per segment](../assets/doelgroeptest/2-selectie.png)

## De test

664 klanten vormen een holdout en krijgen niets. De andere 6.025 worden verdeeld over variant A (3.042) en B (2.983).

| Vergelijking | Verschil per klant | 95%-interval |
|---|---|---|
| A tegen holdout | € 2,68 | € 1,41 tot € 3,96 |
| B tegen holdout | € 0,11 | € -1,15 tot € 1,37 |
| A tegen B | € 2,57 | € 1,79 tot € 3,35 |

A levert in deze data extra omzet op. Bij B is geen effect aangetoond. Dat is iets anders dan "B werkt niet".

## Keuzes

- **Regels, geen model.** Ze zijn uit te leggen en te controleren. Zonder eerdere test met controlegroep is er ook niets om een uplift-model op te trainen.
- **Hash in plaats van `RAND()`.** De holdout blijft bij elke run dezelfde, en is na te rekenen.
- **Omzet per klant, inclusief € 0.** Zo telt zowel meer kopers als een hoger bedrag mee.

## Beperkingen

- De drempels zijn startwaarden en niet getoetst.
- De hash gebruikt alleen `customer_id`. Bij een volgende campagne zit dezelfde groep weer in de holdout. Neem dan de campagnenaam mee in de hash.
- 557 van de 6.025 benaderde klanten hebben geen e-mailadres. De opzet gaat dus uit van een tweede kanaal. Is e-mail het enige kanaal, dan horen zij niet in de selectie.
- Vooraf is niet berekend hoe groot de groepen moesten zijn. Het interval bij B is ruim € 1,25 naar beide kanten: een klein effect is hiermee niet te zien.
- Drie vergelijkingen zonder correctie voor meervoudig toetsen.

## Zelf draaien

1. `python generate_data.py` (nodig: numpy en pandas).
2. Maak in BigQuery een dataset `Campaign` en laad `data/customers.csv` als `customers` en `data/campaign_results.csv` als `campaign_results` (schema automatisch detecteren).
3. Voer de bestanden in `sql/` uit in deze volgorde: `01`, `02`, `03`, `04`.
