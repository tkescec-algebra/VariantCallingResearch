# Uvod u variant calling: od DNA uzorka do prvog ML eksperimenta

> **Svrha dokumenta**  
> Ovaj dokument je uvodna skripta za razumijevanje osnovnih pojmova i toka rada u projektu **VariantCallingResearch**. Fokus je na početnoj fazi: učenje na humanom benchmark uzorku GIAB HG002 prije prijelaza na pseće podatke.

---

## 1. Što pokušavamo napraviti?

Konačni cilj projekta je razviti i evaluirati model koji iz podataka DNA sekvenciranja prepoznaje genetske varijante.

U praktičnom smislu, želimo odgovoriti na pitanje:

> Razlikuje li se DNA analiziranog uzorka od odabrane referentne DNA sekvence na određenoj poziciji — i je li ta razlika stvarna biološka varijanta, a ne greška sekvenciranja ili poravnanja?

U svakodnevnom govoru često se koristi riječ **mutacija**, ali u početnoj tehničkoj fazi precizniji je pojam **genetska varijanta**.

- **Genetska varijanta** je opažena razlika između uzorka i referentnog genoma.
- **Mutacija** je širi biološki pojam; često se koristi kada promjena nastane u pojedincu ili se povezuje s bolešću.
- **Germline varijanta** prisutna je u praktično svim stanicama organizma. DNA iz krvi se najčešće koristi za analizu takvih varijanti.
- **Somatska mutacija** postoji samo u dijelu stanica, primjerice u tumoru. Takav problem obično zahtijeva usporedbu tumorskog i normalnog uzorka istog organizma.

Za početak radimo **germline small-variant calling**, s fokusom na **SNV** varijante.

---

## 2. Cijeli put: od krvi do procjene modela

Pojednostavljeni tok rada izgleda ovako:

```text
Krv uzorka
  ↓
izolacija DNA
  ↓
sekvenciranje
  ↓
FASTQ: kratka očitanja DNA + kvalitete baza
  ↓
poravnanje na referentni genom
  ↓
BAM / CRAM: gdje se svako očitanje uklapa u genom
  ↓
generiranje kandidatnih pozicija
  ↓
variant caller ili naš ML model
  ↓
VCF: predviđene varijante
  ↓
usporedba s truth setom, kada postoji
  ↓
precision, recall, F1 i analiza grešaka
```

U budućem radu s podacima pasa možda nećemo imati savršen truth set. Zato prvo učimo na humanom benchmarku, gdje za određeni uzorak imamo pouzdanu referencu za evaluaciju.

---

## 3. Zašto počinjemo s GIAB HG002, a ne odmah s psima?

Za prvi eksperiment koristimo **GIAB HG002**:

- **GIAB** znači *Genome in a Bottle*.
- **HG002** je dobro karakteriziran ljudski referentni uzorak.
- Za njega postoje benchmark datoteke s poznatim malim varijantama i pouzdanim genomskim regijama.

To nam omogućuje kontrolirano učenje:

```text
HG002 + referentni genom + poravnanja + truth set
=
kontrolirani benchmark za razvoj i evaluaciju
```

Kad naš model predvidi da je neka pozicija varijanta, možemo provjeriti podudara li se predikcija s benchmark “odgovorom”.

Kasnije isti mentalni model prenosimo na pseće podatke, gdje će problem biti realniji i teži zbog ograničenijih benchmark podataka.

---

## 4. Osnovni biološki pojmovi

### 4.1 DNA, baze i genom

DNA je zapis sastavljen od četiri baze:

```text
A, C, G, T
```

Genom je vrlo dugačak niz tih baza, organiziran po kromosomima.

Primjer razlike:

```text
Referenca:  A C G T A A C G
Uzorak:     A C G T G A C G
                         ↑
                    A → G
```

Ovdje se na jednoj poziciji razlikuje jedna baza. Takva promjena je kandidat za SNV.

### 4.2 Aleli

Na jednoj poziciji možemo promatrati:

- **referentni alel**: baza zapisana u referentnom genomu;
- **alternativni alel**: druga baza opažena u analiziranom uzorku.

Primjer:

```text
REF = A
ALT = G
```

---

## 5. Referentni genom i GRCh38

**Referentni genom** je standardizirana DNA sekvenca prema kojoj:

- poravnavamo očitanja;
- opisujemo genomicke pozicije;
- zapisujemo varijante;
- uspoređujemo različite uzorke i alate.

Za početni humani eksperiment ciljamo:

```text
GRCh38
```

GRCh38 je verzija ljudskog referentnog genoma.

### Ključno pravilo kompatibilnosti

Sve glavne datoteke jednog eksperimenta moraju biti usklađene:

```text
reference FASTA
alignment BAM/CRAM
truth VCF
high-confidence BED
```

Moraju koristiti isti referentni build i kompatibilno imenovanje kromosoma.

Primjer nekompatibilnosti:

```text
BAM: GRCh38
Truth VCF: GRCh37
```

Takve datoteke ne smijemo izravno kombinirati bez posebne konverzije koordinata.

Kasnije će kod pasa isti princip vrijediti za odabranu pseću referencu.

---

## 6. FASTA: referentna DNA sekvenca

**FASTA** je format za spremanje DNA sekvence.

Pojednostavljen primjer:

```text
>chr20
ACGTGCTAACTG...
```

- Linija koja počinje znakom `>` označava naziv sekvence, primjerice kromosoma.
- Sljedeće linije sadrže DNA baze.

FASTA je naš “zemljovid” genomskih koordinata.

U projektu FASTA služi za:

- čitanje referentne baze na određenoj poziciji;
- provjeru usklađenosti drugih datoteka;
- interpretaciju i normalizaciju varijanti;
- kasniju izradu pileup reprezentacije za CNN model.

---

## 7. Read i FASTQ: što sekvencer stvarno proizvede

### 7.1 Read

**Read** je kratko očitanje DNA koje proizvede sekvencer.

Sekvencer ne pročita genom kao jednu dugu rečenicu. Umjesto toga, proizvede vrlo velik broj kratkih isječaka.

```text
Dio DNA:
ACTGACCTTAGGCT...

Read 1:
ACTGACCTTAG

Read 2:
CCTTAGGCTAA

Read 3:
TAGGCTAAGTC
```

Preklapanjem velikog broja readova možemo zaključivati koje su baze prisutne u uzorku.

### 7.2 FASTQ

**FASTQ** je format sirovih očitanja sekvencera.

Pojednostavljen zapis:

```text
@read_0001
ACGTTA
+
IIHFG?
```

FASTQ sadrži:

1. identifikator read-a;
2. DNA sekvencu;
3. separator;
4. kodirane kvalitete pojedinih baza.

U Phase 0B najvjerojatnije nećemo raditi direktno s FASTQ-om jer ćemo koristiti već poravnat BAM/CRAM primjer. Ipak, FASTQ je početak cijelog procesa.

---

## 8. Base quality: koliko vjerujemo pojedinoj bazi?

**Base quality** opisuje procjenu sigurnosti da je sekvencer pravilno očitao određenu bazu.

Kvaliteta se često izražava Phred skalom:

```text
Q = -10 log10(P(greške))
```

Praktična interpretacija:

| Phred kvaliteta | Približna vjerojatnost greške |
|---:|---:|
| Q10 | 1 u 10 |
| Q20 | 1 u 100 |
| Q30 | 1 u 1.000 |
| Q40 | 1 u 10.000 |

Visoka base quality jači je dokaz da je pročitana baza stvarna, ali nije sama po sebi dovoljna da se potvrdi varijanta.

---

## 9. Alignment: poravnanje očitanja na referencu

**Alignment** je postupak smještanja svakog read-a na najvjerojatnije mjesto u referentnom genomu.

Primjer:

```text
Referenca:  A C G T A A C G T
Read:          C G T A G C G
                        ↑
                    A → G
```

Razlika između read-a i reference može biti:

- stvarna biološka varijanta;
- greška sekvenciranja;
- pogrešno poravnanje;
- artefakt repetitivne ili niskokompleksne regije;
- posljedica loše kvalitete očitanja.

Variant calling je proces razlikovanja tih mogućnosti.

---

## 10. BAM i CRAM: poravnata očitanja

**SAM** je tekstualni format za poravnanja.

**BAM** je binarni, komprimirani oblik SAM-a.

**CRAM** je dodatno komprimiran format koji se često oslanja na referentnu FASTA datoteku.

Praktična razlika:

```text
FASTQ = što je sekvencer očitao
BAM/CRAM = gdje se očitanje uklapa u referentni genom
```

BAM/CRAM zapis tipično sadrži:

```text
ime read-a
kromosom
početnu poziciju
smjer read-a
sekvencu read-a
base-quality vrijednosti
mapping quality
CIGAR zapis poravnanja
```

### 10.1 Mapping quality

**Mapping quality** govori koliko je aligner siguran da je cijeli read smješten na pravo mjesto u genomu.

To nije isto što i base quality:

```text
Base quality:
Koliko je vjerojatno da je pojedina pročitana baza točna?

Mapping quality:
Koliko je vjerojatno da je cijeli read smješten na pravo mjesto?
```

Read može imati visoke base-quality vrijednosti, ali nisku mapping quality ako se vrlo slična sekvenca pojavljuje na više mjesta u genomu.

### 10.2 Indeksi datoteka

Velike genomics datoteke koriste indekse za brzi dohvat malih regija.

Tipični parovi:

```text
sample.bam
sample.bam.bai

sample.cram
sample.cram.crai

truth.vcf.gz
truth.vcf.gz.tbi
```

Indeks omogućuje rad nad malim intervalom, primjerice:

```text
chr20:10,000,000-10,010,000
```

bez čitanja cijele datoteke.

---

## 11. Coverage ili depth

**Coverage** odnosno **depth** je broj readova koji prekrivaju određenu poziciju.

Primjer:

```text
Pozicija chr20:1000

Read 1: A
Read 2: A
Read 3: A
Read 4: G
Read 5: G
Read 6: A
Read 7: A
Read 8: A
Read 9: G
Read10: A
```

Tada imamo:

```text
depth = 10
A count = 7
G count = 3
```

Ako je referentna baza `A`, baza `G` postaje kandidatni alternativni alel.

No to još nije dokaz stvarne varijante. Potrebno je gledati i:

- base quality readova;
- mapping quality readova;
- broj readova koji podržavaju alternativni alel;
- pokrivenost;
- zastupljenost alternativnog alela po smjerovima;
- lokalni kontekst i kvalitetu poravnanja.

---

## 12. Allele fraction i genotype

### 12.1 Allele fraction

**Allele fraction** ili **allele balance** je omjer readova koji podržavaju alternativni alel.

```text
alt_count = 3
depth = 10

allele_fraction = 3 / 10 = 0.30
```

Kod diploidnog germline uzorka često intuitivno očekujemo:

```text
heterozigotna varijanta: približno 0.5
homozigotna alternativna varijanta: približno 1.0
```

U realnim podacima vrijednosti nisu savršene zbog slučajnosti, coveragea i tehničkih utjecaja.

### 12.2 Genotype

Za diploidne organizme genotip se često zapisuje ovako:

```text
0/0 = obje kopije odgovaraju referenci
0/1 = jedna referentna i jedna alternativna kopija
1/1 = obje kopije imaju alternativni alel
```

Ako je `REF=A` i `ALT=G`:

```text
0/0 → A/A
0/1 → A/G
1/1 → G/G
```

---

## 13. SNV i indel

### 13.1 SNV

**SNV** znači *single-nucleotide variant*: promjena jedne baze.

```text
A → G
C → T
```

To je prvi tip varijante koji analiziramo jer predstavlja najčišći početni problem.

### 13.2 Indel

**Indel** znači insercija ili delecija: umetanje ili brisanje jedne ili više baza.

```text
Referenca: ACGTAA
Uzorak:    ACGTTAA
                 ↑
          umetnut T
```

Indeli su teži od SNV-ova jer utječu na poravnanje, osobito u repetitivnim regijama. Zato ih odgađamo za kasniju fazu.

---

## 14. VCF: zapis zaključene varijante

**VCF** znači *Variant Call Format*.

VCF ne sadrži sve pojedinačne readove. On bilježi zaključak variant-calling procesa.

Pojednostavljen VCF red:

```text
#CHROM  POS   ID  REF ALT QUAL FILTER INFO FORMAT SAMPLE
chr20   1000  .   A   G   99   PASS   .    GT     0/1
```

Značenje glavnih polja:

| Polje | Značenje |
|---|---|
| `CHROM` | kromosom |
| `POS` | pozicija |
| `REF` | baza u referentnom genomu |
| `ALT` | alternativna baza |
| `QUAL` | procijenjena kvaliteta poziva |
| `FILTER` | prolazi li definirane kriterije kvalitete |
| `FORMAT` | koji se podaci prikazuju po uzorku |
| `GT` | genotip uzorka |

Najvažnija razlika:

```text
BAM/CRAM = dokazi, odnosno pojedinačni readovi
VCF = zaključak o varijanti
```

---

## 15. Truth VCF: benchmark odgovor

**Truth VCF** je referentni skup varijanti koji koristimo za evaluaciju.

Za HG002, truth VCF predstavlja dobro karakterizirane varijante u područjima gdje je benchmark dovoljno pouzdan.

U našem supervised-learning kontekstu:

```text
naš model predvidi varijantu
        ↓
usporedba s truth VCF-om
        ↓
odluka je li predikcija točna
```

Unutar pouzdanog benchmark područja možemo koristiti oznake poput:

```text
1 = potvrđena varijanta prema truth setu
0 = nema potvrđene varijante prema truth setu
```

Važna napomena:

> “Nije u truth VCF-u” nije automatski valjan negativni primjer u svakom dijelu genoma.

Zato koristimo high-confidence BED.

---

## 16. BED i high-confidence regije

**BED** je jednostavan format za zapis genomskih intervala.

Primjer:

```text
chr20   1000000   1010000
```

**High-confidence BED** označava regije genoma u kojima benchmark smatra da su small-variant pozivi dovoljno pouzdani za evaluaciju.

Praktično pravilo:

```text
Unutar high-confidence BED-a:
možemo relativno pouzdano uspoređivati predikcije s truth VCF-om.

Izvan high-confidence BED-a:
ne smijemo jednostavno pretpostaviti da je odsutnost zapisa u truth VCF-u pravi negativni primjer.
```

Za početni eksperiment vrijedi:

```text
labeliranje i evaluaciju radimo samo unutar high-confidence BED intervala.
```

---

## 17. Kako su FASTA, BAM/CRAM, truth VCF i BED povezani?

Promatrajmo primjer lokacije:

```text
chr20:10,000,123
```

### FASTA odgovara

```text
Koja je referentna baza na toj poziciji?
```

Primjer odgovora:

```text
A
```

### BAM/CRAM odgovara

```text
Što su readovi uzorka pročitali na toj poziciji?
Koliko ih je?
Koje baze podržavaju?
Kakve su im kvalitete?
```

Primjer:

```text
depth = 30
A = 15
G = 15
alternativni G readovi imaju visoke kvalitete
mapping quality je visoka
```

### Truth VCF odgovara

```text
Je li benchmark za HG002 potvrdio A → G varijantu ovdje?
```

Primjer:

```text
Da: REF=A, ALT=G, GT=0/1
```

### High-confidence BED odgovara

```text
Je li ovo dopuštena i pouzdana benchmark regija?
```

Primjer:

```text
Da: pozicija pripada high-confidence intervalu
```

Kada je sve usklađeno, dobivamo kvalitetan trening ili evaluacijski primjer:

```text
FASTA: referenca A
BAM/CRAM: kvalitetni dokazi za G
Truth VCF: potvrđuje A → G
BED: regija je pouzdana za benchmark
```

---

## 18. Što će prvi tablični model vidjeti?

Prvi model neće čitati cijeli genom kao tekst niti koristiti neuronsku mrežu.

Za svaki kandidatni SNV izradit ćemo jedan red tablice.

| Značajka | Primjer |
|---|---:|
| `depth` | 30 |
| `ref_count` | 15 |
| `alt_count` | 15 |
| `alt_fraction` | 0.50 |
| `mean_ref_base_quality` | 34 |
| `mean_alt_base_quality` | 35 |
| `mean_ref_mapping_quality` | 58 |
| `mean_alt_mapping_quality` | 60 |
| `forward_alt_count` | 8 |
| `reverse_alt_count` | 7 |
| `reference_base` | A |
| `alternate_base` | G |
| `label` | 1 |

Model će učiti koje kombinacije signala više nalikuju stvarnoj varijanti, a koje tehničkom artefaktu.

Kasnije, u pileup/CNN fazi, model će dobiti detaljniju strukturiranu reprezentaciju svih readova oko kandidatne pozicije.

---

## 19. Što je napravljeno u Phase 0A?

Phase 0A nije bio bioinformatički eksperiment. Bio je priprema za uredan i reproducibilan istraživački rad.

### 19.1 Odvajanje odgovornosti u repozitoriju

```text
data/       = ulazni i obrađeni podaci
src/        = programska logika
configs/    = definicije eksperimenata
outputs/    = figure, tablice, modeli i izvještaji
docs/       = odluke, dnevnik rada, rezultati i reference
```

To omogućuje da za svaki rezultat kasnije možemo odgovoriti:

> Kojom verzijom podataka, kojim kodom, kojom konfiguracijom i kojim random seedom je rezultat dobiven?

### 19.2 Odluka o prvom benchmarku

Projekt je započeo s humanim GIAB HG002 benchmarkom prije psećih podataka.

### 19.3 Ograničenje početnog opsega

Prvi model radi samo:

```text
binary SNV candidate classification
```

Ne pokušavamo odmah rješavati cijeli genom, indele, strukturne varijante, somatske mutacije, CNN ili Transformer modele.

### 19.4 Metadata contracts

Datoteka `src/io/input_contracts.py` zasad ne čita genomics datoteke.

Ona definira očekivane metapodatke za:

- referentnu FASTA datoteku;
- BAM ili CRAM poravnanje;
- truth VCF;
- high-confidence BED.

Svrha je rano otkrivanje grešaka poput:

```text
BAM koristi GRCh38, a truth VCF GRCh37
ili
alignment pripada drugom uzorku
ili
CRAM nema kompatibilnu referentnu FASTA datoteku
```

### 19.5 Konfiguracija za Phase 0B

Datoteka:

```text
configs/phase0b_hg002_micro_example.yaml
```

opisuje sljedeći eksperiment bez skrivanja odluka unutar notebooka.

---

## 20. Što još ne radimo?

U ovoj točki projekta ne radimo:

```text
sekvenciranje
FASTQ quality control
poravnanje readova
pozivanje varijanti na cijelom genomu
treniranje modela
rad s psećim uzorcima
```

To je namjerno. Prije modeliranja moramo razumjeti podatke i njihove odnose.

---

## 21. Mentalna mapa za pamćenje

```text
FASTA
= referentni genom: “što se očekuje”

FASTQ
= sirova očitanja: “što je instrument pročitao”

BAM / CRAM
= poravnata očitanja: “gdje se što pročitalo”

VCF
= zaključene varijante: “što pipeline ili model tvrdi”

Truth VCF
= benchmark odgovor: “što smatramo potvrđenim”

BED
= skup genomskih intervala: “gdje je usporedba dopuštena i pouzdana”

GIAB HG002
= poznati ljudski uzorak za učenje i validaciju

GRCh38
= verzija ljudskog referentnog genoma koju svi ulazi trebaju dijeliti
```

---

## 22. Sljedeća faza: Phase 0B

Sljedeći korak je **read-only upoznavanje s realnim podacima**.

Ne treniramo model. Odabrat ćemo mali, kompatibilan HG002/GRCh38 primjer i za nekoliko pozicija provjeriti:

```text
referentnu bazu iz FASTA
↓
readove i njihove kvalitete iz BAM/CRAM
↓
truth VCF zapis
↓
pripadnost high-confidence BED području
```

Cilj Phase 0B je da za konkretnu genomsku poziciju možeš objasniti:

1. što referenca kaže;
2. što readovi pokazuju;
3. potvrđuje li benchmark varijantu;
4. smijemo li tu poziciju koristiti za evaluaciju.

Tek nakon toga prelazimo na ekstrakciju značajki i prvi tablični SNV klasifikator.

---

## 23. Brza samoprovjera

Prije prelaska na Phase 0B pokušaj vlastitim riječima odgovoriti:

1. Koja je razlika između FASTQ i BAM/CRAM datoteke?
2. Zašto BAM/CRAM i truth VCF moraju biti usklađeni s istom verzijom reference?
3. Koja je razlika između base quality i mapping quality?
4. Zašto odsutnost varijante u truth VCF-u nije dovoljan negativni primjer izvan high-confidence BED regije?
5. Što razlikuje BAM/CRAM od VCF datoteke?
6. Zašto najprije radimo samo SNV, a ne i indele?
7. Zašto je HG002 dobar početni benchmark prije rada s psećim uzorcima?
