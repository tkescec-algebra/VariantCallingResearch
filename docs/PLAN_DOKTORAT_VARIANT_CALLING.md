# Plan istraživanja i učenja: detekcija mutacija u DNA uz strojno učenje

> **Status dokumenta:** početna radna verzija  
> **Namjena:** dugoročni, živi plan za učenje, razvoj eksperimenata i postupno oblikovanje doktorske teme.  
> **Važno:** plan se namjerno mijenja kroz rad. Svaka faza može biti dopunjena novim odlukama, rezultatima, poveznicama na repozitorije, skripte i znanstvene radove.

---

## 1. Polazni kontekst

Kolega će raditi sekvenciranje DNA iz uzoraka krvi pasa. Cilj ovog istraživačkog smjera je razviti, evaluirati i postupno unaprijediti model za pronalaženje genetskih varijanti, odnosno mutacija, iz podataka dobivenih sekvenciranjem DNA.

Početni fokus treba biti na **germline variant callingu**: pronalaženju nasljednih varijanti prisutnih u DNA uzorka. To je najvjerojatniji početni scenarij kada se radi s DNA iz krvi pasa, bez uparenog tumorskog i normalnog uzorka.

Kasnije treba potvrditi sljedeće:

- vrstu sekvenciranja: Whole Genome Sequencing (WGS), Whole Exome Sequencing (WES), ciljani panel ili drugo;
- platformu sekvenciranja i karakteristike očitanja;
- planirani coverage;
- dostupnost kliničkih ili fenotipskih podataka;
- postoji li neovisna laboratorijska validacija dijela varijanti;
- radi li se samo o germline varijantama ili će se kasnije uključiti i somatske mutacije.

---

## 2. Dugoročna vizija doktorskog rada

Mogući dugoročni smjer rada:

> Razvoj i evaluacija modela dubokog učenja za detekciju germline varijanti u psećim genomima, uz ograničenu dostupnost pouzdanih psećih truth-setova i mogući prijenos znanja iz humanih benchmark podataka.

Kraća radna formulacija teme:

> **Deep learning for canine genomic variant calling under limited truth-set availability.**

Potencijalni znanstveni doprinosi mogu uključivati:

1. razvoj psećoj domeni prilagođene reprezentacije poravnatih očitanja;
2. transfer learning s humanih benchmark skupova na pseće podatke;
3. semi-supervised ili pseudo-label pristup za podatke bez potpunog truth-seta;
4. usporedbu psećih referentnih genoma i njihov utjecaj na kvalitetu pozivanja varijanti;
5. analizu kvalitete po pasminama, coverageu, tipu varijante i genomskom kontekstu;
6. razvoj računalno učinkovitog modela pogodnog za lokalne ili ograničene računalne resurse;
7. pouzdanost predikcije, kalibraciju vjerojatnosti i objašnjivost odluka modela.

---

## 3. Osnovni problem: što zapravo radi variant caller?

Pojednostavljeni tok podataka:

```text
FASTQ očitanja
  ↓
kontrola kvalitete i predobrada
  ↓
poravnanje na referentni genom
  ↓
BAM/CRAM poravnanja
  ↓
otkrivanje kandidata za varijante
  ↓
model / variant caller
  ↓
VCF datoteka s predviđenim varijantama
  ↓
usporedba s truth-setom ili druga validacija
```

Na svakoj kandidatnoj poziciji model pokušava razlikovati:

- stvarnu genetsku varijantu;
- pogrešku sekvenciranja;
- pogrešku poravnanja;
- artefakt niske kvalitete;
- problematičnu regiju genoma, primjerice ponavljajuću ili low-complexity regiju.

Početne klase varijanti:

- **SNV** — promjena jedne nukleotidne baze;
- **indel** — mala insercija ili delecija;
- kasnije: strukturne varijante, copy-number varijante i složenije promjene.

Za prvi radni eksperiment fokus treba biti samo na **SNV-ovima**, a indeli se uvode nakon što osnovni pipeline postane stabilan.

---

## 4. Zašto ne početi odmah s psećim podacima?

Pseći podaci su konačni cilj, ali nisu idealni za prvi eksperiment jer je često teško dobiti kvalitetan i potpuno pouzdan skup stvarnih varijanti za evaluaciju.

Za početno učenje i razvoj preporučuje se koristiti ljudski benchmark skup podataka:

- dostupan je referentni genom;
- dostupna su poravnata očitanja;
- postoje pouzdane poznate varijante;
- postoje high-confidence regije za korektnu evaluaciju;
- rezultati se mogu usporediti sa standardnim alatima i objavljenim radovima.

Time se odvajaju dva problema:

1. **Je li pipeline i model tehnički ispravan?**
2. **Kako se model prenosi i prilagođava psećoj domeni?**

---

## 5. Preporučeni početni benchmark

### 5.1. Dataset

Početni benchmark:

```text
Genome in a Bottle (GIAB)
uzorak: HG002 / NA24385
referentni genom: GRCh38
početni opseg: mali dio jednog kromosoma, zatim chr20
```

Za rad su potrebni sljedeći resursi:

```text
- referentni genom u FASTA formatu
- indeksirane poravnate očitanja u BAM ili CRAM formatu
- truth VCF s poznatim varijantama
- high-confidence BED regije
```

### 5.2. Zašto HG002?

HG002 je prikladan jer omogućava mjerljivu i reproducibilnu evaluaciju. Model se može ocjenjivati samo u visokopouzdanim regijama, gdje postoji dovoljno dobra referentna oznaka o tome je li varijanta stvarna.

### 5.3. Prvi radni opseg

Ne obrađivati odmah cijeli genom. Predloženi progresivni opseg:

```text
1. vrlo mali genomski interval za provjeru koda
2. veći interval istog kromosoma
3. cijeli chr20
4. odvojeni kromosomi za train / validation / test
```

Primjer kasnije podjele bez prostornog curenja podataka:

```text
train: chr1 ili skup kromosoma
validation: chr21
finalni test: chr20
```

Dok se ne dođe do te faze, može se koristiti podjela regija unutar jednog kromosoma samo za tehnički prototip. Takav rezultat ne smije se tumačiti kao konačna znanstvena evaluacija.

---

## 6. Faza 0 — okruženje, pojmovi i reproduktivnost

### Cilj

Postaviti reproducibilno radno okruženje i razumjeti osnovne datoteke u genomici prije treniranja bilo kakvog modela.

### Minimalni alati

```text
Python
Conda ili venv
Git
JupyterLab ili VS Code
samtools
bcftools
bedtools
minimap2 ili BWA-MEM2 (ovisno o tipu očitanja)
Nextflow ili Snakemake kasnije za workflow automatizaciju
```

### Pojmovi koje treba praktično razumjeti

- FASTA i referentni genom;
- FASTQ i kvaliteta baze;
- BAM/CRAM, indeks BAM-a i CIGAR zapis;
- VCF i genotype polja;
- BED i high-confidence regije;
- depth / coverage;
- allele depth i allele fraction;
- base quality i mapping quality;
- precision, recall i F1;
- true positive, false positive i false negative;
- razlikovanje train, validation i test podataka.

### Izlaz faze

- lokalni repozitorij projekta;
- dokumentirana struktura mapa;
- skripta koja može otvoriti BAM, VCF i BED datoteke;
- mali reproducibilni notebook koji prikazuje nekoliko pozicija iz poravnanja;
- `README.md` s uputama za pokretanje.

---

## 7. Faza 1 — prvi jednostavni ML eksperiment: tablični SNV klasifikator

### Glavna ideja

Napraviti model koji za kandidatnu genomsku poziciju predviđa je li riječ o stvarnom SNV-u ili lažnom kandidatu.

Ovo nije pokušaj potpune zamjene profesionalnih variant callera. Cilj je razumjeti signal, šum, evaluaciju i cijeli tok podataka kroz mali, objašnjiv eksperiment.

### 7.1. Ulazni podaci

Za svaku kandidatnu poziciju iz BAM poravnanja generirati značajke kao što su:

```text
- referentna baza
- kandidatska alternativna baza
- ukupni depth
- broj očitanja s alternativnim alelom
- allele fraction alternativnog alela
- prosječna base quality za referentni alel
- prosječna base quality za alternativni alel
- prosječna mapping quality za referentni alel
- prosječna mapping quality za alternativni alel
- broj forward i reverse očitanja
- mjera strand biasa
- udaljenost od najbližeg indela
- lokalni coverage kontekst
- jednostavne oznake sekvencijskog konteksta
```

### 7.2. Oznake

```text
label = 1  → kandidat odgovara varijanti iz truth VCF-a
label = 0  → kandidat ne odgovara truth varijanti
```

Oznake treba stvarati samo unutar high-confidence BED regija.

### 7.3. Početni modeli

Preporučeni redoslijed:

```text
1. Logistic Regression
2. Random Forest
3. XGBoost ili LightGBM
4. mali MLP
```

### 7.4. Obavezni baseline

Uz ML modele treba imati i jednostavan heuristički baseline, npr. pravilo temeljeno na:

```text
alt_count >= prag
allele_fraction >= prag
base_quality >= prag
mapping_quality >= prag
```

To sprječava situaciju u kojoj složeniji model izgleda dobro, ali zapravo nije bolji od nekoliko jednostavnih pragova.

### 7.5. Evaluacija

Primarne metrike:

```text
precision
recall
F1-score
PR-AUC
```

Dodatne analize:

```text
ROC-AUC
confusion matrix
rezultati po coverage binovima
rezultati po allele-fraction binovima
analiza false positive i false negative slučajeva
važnost značajki za tablične modele
```

### 7.6. Izlaz faze

- dataset tabličnih značajki;
- reproducibilan split podataka;
- baseline pravila;
- najmanje tri ML modela;
- tablica rezultata;
- grafovi precision–recall i pogrešaka po coverageu;
- kratki tehnički izvještaj s nalazima i ograničenjima.

---

## 8. Faza 2 — pileup reprezentacija i mali CNN model

### Glavna ideja

Umjesto ručno dizajniranih tabličnih značajki, model dobiva lokalni prikaz poravnatih očitanja oko kandidatne pozicije.

Primjer konceptualne reprezentacije:

```text
retci: očitanja
stupci: pozicije oko kandidata
kanali: baza, kvaliteta baze, kvaliteta poravnanja, strand, match/mismatch, insertion/deletion signal
```

To je pojednostavljena varijanta ideje na kojoj se temelje moderni deep-learning pristupi poput DeepVarianta.

### 8.1. Minimalni model

```text
ulaz: mala pileup matrica, npr. 32–64 reads × 41–101 pozicija × više kanala
model: mali CNN
izlaz: vjerojatnost da kandidat predstavlja stvarni SNV
```

### 8.2. Eksperimentalna pitanja

- Koliko širina lokalnog prozora utječe na rezultat?
- Koliko očitanja treba zadržati?
- Je li korisno sortirati očitanja po kvaliteti, poziciji ili alelu?
- Koje informacije treba kodirati u kanalima?
- Gdje CNN griješi u odnosu na tablični model?
- Daje li model dobitak u odnosu na ručno izrađene značajke?

### 8.3. Evaluacija

Isti testni skup i iste osnovne metrike kao u Fazi 1. Usporedba treba sadržavati:

```text
heuristički baseline
najbolji tablični model
mali CNN
```

### 8.4. Izlaz faze

- generator pileup primjera;
- model i skripta za treniranje;
- usporedna evaluacija s Fazom 1;
- galerija tipičnih točnih i pogrešnih predikcija;
- dokumentirana odluka o tome treba li ići dalje s CNN pristupom.

---

## 9. Faza 3 — standardni variant-caller baselineovi

### Cilj

Usporediti vlastite prototipove s postojećim alatima. Vlastiti model ne smije se interpretirati bez referentne točke.

### Kandidati za baseline

```text
DeepVariant
bcftools mpileup / call
GATK HaplotypeCaller
FreeBayes
```

Ne moraju svi alati biti uvedeni odjednom. Preporučeni početni redoslijed:

```text
1. bcftools kao jednostavni klasični baseline
2. DeepVariant kao suvremeni deep-learning baseline
3. GATK ili FreeBayes prema potrebi
```

### Pitanja za usporedbu

- Kako se mijenjaju precision, recall i F1 po tipu varijante?
- Jesu li pogreške vlastitog modela iste kao pogreške postojećih alata?
- Postoje li regije u kojima vlastiti pristup daje drukčiju prednost?
- Koliko vremena, memorije i GPU resursa zahtijeva svaki pristup?

### Izlaz faze

- standardiziran benchmark protokol;
- tablica kvalitete i performansi;
- analiza pogrešaka;
- jasna odluka o tome što je realna početna istraživačka niša.

---

## 10. Faza 4 — proširenje na indele

Nakon stabilnog SNV pipelinea, uvode se male insercije i delecije.

### Zašto je ovo zasebna faza?

Indeli su teži jer uključuju:

- složenije CIGAR zapise;
- drugačije obrasce grešaka;
- problematična poravnanja;
- veću ovisnost o lokalnom haplotipskom kontekstu;
- složenije definiranje kandidata i oznaka.

### Cilj

Prvo provjeriti koliko postojeći pristup gubi na indelima, zatim postupno prilagoditi reprezentaciju i model.

### Izlaz faze

- odvojeni SNV i indel rezultati;
- analiza utjecaja duljine indela;
- dokumentiran plan eventualne haplotipske ili sequence-model nadogradnje.

---

## 11. Faza 5 — prijelaz na pseće genome

### 11.1. Referentni genom

Potrebno je prije rada donijeti dokumentiranu odluku o referentnom genomu. Kandidati mogu uključivati:

```text
CanFam3.1
GSD_1.0 / canFam4
```

Odluka ne smije biti samo tehnička. Referenca utječe na poravnanje, broj kandidata, dostupne anotacije, kompatibilnost javnih podataka i usporedivost s ranijim radovima.

### 11.2. Glavni problem: nedostatak truth-seta

Za pseće podatke možda neće postojati jednako pouzdane oznake kao za GIAB HG002. Zato treba unaprijed razmotriti više strategija:

```text
- konsenzus više etabliranih variant callera
- high-confidence pseudo-labels
- laboratorijska validacija podskupa varijanti
- ručna ekspertna provjera reprezentativnih slučajeva
- transfer learning s humanog modela
- self-supervised ili semi-supervised pretreniranje na psećim očitanjima
```

### 11.3. Preporučeni redoslijed prijenosa

```text
1. pokrenuti postojeći baseline na psećim podacima
2. analizirati kvalitetu poravnanja i distribucije značajki
3. usporediti pseću i humanu domenu
4. testirati model treniran na humanim podacima bez prilagodbe
5. testirati fine-tuning na psećim pseudo-label podacima
6. provesti ciljanu validaciju najvažnijih nalaza
```

### 11.4. Analize specifične za pseću domenu

- razlike među pasminama;
- utjecaj inbreedinga i populacijske strukture;
- distribucija coveragea;
- kvaliteta referentnog genoma;
- genomskie regije s velikom varijabilnošću;
- razlike u platformama i protokolima sekvenciranja;
- klinička ili fenotipska relevantnost predviđenih varijanti.

### Izlaz faze

- pseći pilot dataset;
- dokumentirana referenca i pipeline;
- baseline rezultati;
- strategija oznaka / validacije;
- prvi dokaz izvedivosti za canine-specific model.

---

## 12. Faza 6 — napredne istraživačke ideje

Ovu fazu ne treba prerano zaključavati. Aktivira se tek nakon što osnovni pipeline, baselineovi i pseći pilot postoje.

Mogući smjerovi:

### A. Transfer learning: human → canine

- pretreniranje na humanim benchmark podacima;
- fine-tuning na psećim podacima;
- usporedba s treniranjem od nule;
- analiza koliko psećih označenih primjera je potrebno za korisnu prilagodbu.

### B. Semi-supervised learning i pseudo-labels

- visoko-pouzdani konsenzus baseline alata kao pseudo-oznake;
- učeni model koji procjenjuje pouzdanost pseudo-oznaka;
- aktivno učenje za odabir malog broja varijanti za laboratorijsku validaciju.

### C. Modeli svijesni nesigurnosti

- kalibracija predikcijskih vjerojatnosti;
- abstention / “unknown” klasa za nesigurne slučajeve;
- prioritetizacija kandidata za dodatnu provjeru;
- analiza pouzdanosti prema coverageu i genomskom kontekstu.

### D. Računalna učinkovitost

- manji CNN ili transformer hibrid;
- kvantizacija ili optimizacija inferencije;
- usporedba kvalitete i troška;
- mogućnost rada na ograničenoj infrastrukturi.

### E. Interpretabilnost

- vizualizacija pileup obrazaca;
- analiza važnosti kanala;
- protokoli za pregled teških ili konfliktnih slučajeva;
- spajanje predikcije s dokazima iz očitanja.

---

## 13. Eksperimentalna metodologija i pravila kvalitete

### 13.1. Sprječavanje curenja podataka

Genomske pozicije blizu jedna drugoj nisu nužno nezavisne. Zato train, validation i test podaci trebaju biti odvojeni po kromosomima ili dovoljno udaljenim regijama kada se rade ozbiljnije evaluacije.

### 13.2. Odvojeno izvještavanje

Uvijek odvojeno prikazati rezultate za:

```text
SNV
indele
ukupno
coverage binove
allele-fraction binove
problematične / low-complexity regije, kada su dostupne oznake
```

### 13.3. Metrike

Za neuravnotežen problem glavni fokus treba biti na:

```text
precision
recall
F1
PR-AUC
```

ROC-AUC može biti dopunska metrika, ali ne smije biti jedina ili glavna mjera uspjeha.

### 13.4. Reproduktivnost

Za svaki eksperiment zapisati:

```text
verzije podataka
referentni genom
verzije alata
parametre pipelinea
seedove
train/validation/test split
hardver
trajanje treninga i inferencije
putanju do checkpointa i rezultata
```

### 13.5. Usporedbe

Svaka tvrdnja o poboljšanju mora biti uspoređena s relevantnim baselineom. Za ozbiljnije rezultate koristiti više seedova i, kada je prikladno, intervale pouzdanosti ili statističke testove.

---

## 14. Predložena struktura repozitorija

```text
variant-calling-research/
├── README.md
├── docs/
│   ├── PLAN_DOKTORAT_VARIANT_CALLING.md
│   ├── DATASET_DECISIONS.md
│   ├── EXPERIMENT_LOG.md
│   ├── RESULTS_REGISTER.md
│   └── REFERENCES.md
├── configs/
├── data/
│   ├── raw/
│   ├── interim/
│   ├── processed/
│   └── metadata/
├── notebooks/
├── src/
│   ├── io/
│   ├── features/
│   ├── pileup/
│   ├── models/
│   ├── training/
│   ├── evaluation/
│   └── visualization/
├── workflows/
├── scripts/
├── tests/
├── outputs/
│   ├── figures/
│   ├── tables/
│   ├── models/
│   └── reports/
└── environment/
```

Napomena: velike genomičke datoteke, BAM/CRAM datoteke i checkpointi ne bi trebali biti u Git repozitoriju. Treba koristiti `.gitignore`, metapodatke i eventualno DVC ili drugi sustav za verzioniranje velikih podataka.

---

## 15. Prvi konkretni eksperiment

### Naziv

> **Toy SNV caller na GIAB HG002, GRCh38, chr20 subsetu**

### Cilj

Napraviti reproducibilan klasifikator koji razlikuje stvarne SNV varijante od lažnih kandidata na malom, kontroliranom dijelu ljudskog benchmark genoma.

### Koraci

1. Preuzeti referentni genom, mali BAM/CRAM subset, truth VCF i high-confidence BED.
2. Odabrati mali interval na chr20 za provjeru pipelinea.
3. Generirati SNV kandidate iz poravnanja.
4. Izračunati osnovne tablične značajke.
5. Kandidatima dodijeliti oznake iz truth VCF-a unutar high-confidence regija.
6. Napraviti train/validation/test podjelu.
7. Izraditi heuristički baseline.
8. Istrenirati Logistic Regression, Random Forest i XGBoost ili LightGBM.
9. Izmjeriti precision, recall, F1 i PR-AUC.
10. Analizirati false positive i false negative slučajeve.
11. Dokumentirati ograničenja i idući eksperiment.

### Minimalna definicija uspjeha

Eksperiment je uspješan ako:

- cijeli pipeline radi reproducibilno od ulaznih datoteka do metrike;
- testni podaci nisu korišteni za podešavanje modela;
- model se uspoređuje s heurističkim baselineom;
- rezultati uključuju analizu pogrešaka, ne samo jednu ukupnu metriku;
- sve odluke i parametri su zapisani.

---

## 16. Otvorena pitanja za buduće odluke

1. Koju vrstu sekvenciranja će kolega stvarno raditi?
2. Koliko uzoraka pasa će biti dostupno?
3. Koje pasmine i kliničke skupine će biti zastupljene?
4. Koliki će biti coverage i kvaliteta očitanja?
5. Hoće li postojati tehnički replikati?
6. Hoće li se uzorci validirati dodatnom metodom?
7. Koji pseći referentni genom najbolje odgovara skupu podataka?
8. Koji je stvarni cilj: opći germline caller, prioritetizacija patogenih varijanti ili detekcija specifičnog skupa mutacija?
9. Je li potrebna klinička interpretacija nakon variant callinga?
10. Koja je dopuštena računalna infrastruktura za treniranje i inferenciju?

---

## 17. Plan sljedećeg rada

### Neposredno sljedeći korak

Izraditi **Fazu 0 kao praktični mini-projekt**:

```text
- postaviti Python okruženje
- preuzeti mali HG002/GIAB primjer
- otvoriti BAM, VCF i BED datoteke
- vizualno pregledati nekoliko poznatih SNV pozicija
- izraditi prvi notebook i zapisati opažanja
```

### Nakon toga

Izraditi točnu specifikaciju Faze 1:

```text
- odabir intervala i kandidata
- definicija značajki
- metoda stvaranja negativnih primjera
- pravila za labeliranje
- train/validation/test split
- baseline pravila
- format rezultata i grafova
```

---

## 18. Dnevnik promjena dokumenta

| Datum | Promjena | Razlog / odluka |
|---|---|---|
| 2026-06-23 | Kreirana početna verzija plana | Uspostavljanje postupnog puta od humanog benchmarka do pseće domene |

