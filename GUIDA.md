# Menù di Casa: mettere online l'app senza Claude

Servono circa 15 minuti, una volta sola. Tutto è gratuito:

- **Firebase** (di Google) tiene i dati e li sincronizza tra i vostri due iPhone, anche dopo che siete rimasti senza rete.
- **GitHub Pages** pubblica la pagina e vi dà un indirizzo da aprire in Safari.

I passaggi sono quattro:

1. Creare il database su Firebase.
2. Incollare la configurazione nel file `firebase-config.js`.
3. Pubblicare la cartella su GitHub Pages.
4. Aprire l'app sugli iPhone e importare i vostri dati.

---

## 1. Creare il database su Firebase

1. Vai su <https://console.firebase.google.com> ed entra con un account Google.
2. Clicca **Crea un progetto** (o **Aggiungi progetto**).
   - Nome: per esempio `menu-di-casa`.
   - Google Analytics: puoi disattivarlo.
3. **Attiva l'accesso anonimo.** Gli iPhone si collegano senza email né password, ma Firebase vuole comunque un accesso.
   - Nel menu a sinistra apri **Build → Authentication** e premi **Inizia**.
   - Nella scheda **Sign-in method** scegli **Anonimo**, attivalo e salva.
4. **Crea il database.**
   - Apri **Build → Firestore Database** e premi **Crea database**.
   - Località: `eur3 (Europe)`.
   - Modalità: **produzione**.
5. **Imposta le regole di sicurezza.**
   - Nel database apri la scheda **Regole**.
   - Cancella tutto e incolla il contenuto del file `firestore.rules` di questa cartella.
   - Premi **Pubblica**.

## 2. Collegare l'app al progetto

1. Nella console Firebase clicca l'ingranaggio ⚙️ → **Impostazioni progetto**.
2. Sotto **Le tue app** premi l'icona **`</>`** (Web).
   - Nome: `menu`.
   - **Non** attivare Firebase Hosting.
   - Premi **Registra app**.
3. Firebase mostra un blocco `const firebaseConfig = { apiKey: "...", ... }`.
4. Apri `firebase-config.js` con il Blocco note e sostituisci i valori vuoti con quelli di Firebase (`apiKey`, `authDomain`, `projectId`, `storageBucket`, `messagingSenderId`, `appId`). Salva.

Questi valori possono stare su un sito pubblico: identificano il progetto ma non danno accesso ai dati. A proteggere i vostri dati sono le regole del passo 1 e il codice di casa, che conoscete solo voi due.

## 3. Pubblicare la pagina su GitHub Pages

1. Crea un account gratuito su <https://github.com>, se non ce l'hai.
2. In alto a destra premi **+ → New repository**.
   - Nome: per esempio `menu`.
   - Visibilità: **Public**. GitHub Pages gratuito richiede un repository pubblico; i vostri dati però stanno in Firebase, non qui.
   - Premi **Create repository**.
3. Nella pagina del repository clicca **uploading an existing file**.
4. Trascina **tutti i file di questa cartella**, cioè:
   - `index.html`, `seed.js`, `firebase-config.js`, `sw.js`, `manifest.webmanifest`;
   - `icon-180.png`, `icon-192.png`, `icon-512.png`.

   Puoi caricare anche `firestore.rules` e questa guida: non danno fastidio.
5. Premi **Commit changes**.
6. Vai su **Settings → Pages**.
   - In **Branch** scegli `main` e la cartella `/ (root)`.
   - Premi **Save**.
7. Dopo uno o due minuti, in alto nella stessa pagina compare l'indirizzo, per esempio `https://tuonome.github.io/menu/`.

## 4. Primo avvio sugli iPhone

**Chi inizia**

1. Apri l'indirizzo in **Safari**.
2. Premi **Crea la nostra casa**. L'app parte già con le ricette di esempio, l'archivio veg e i libri.
3. Nella scheda **Casa** premi **Importa backup** e scegli il file `dati-casa-backup.json`. Contiene il piano, le ricette e la lista che avevate su Claude.
   - Il file è sul computer, nella cartella `claude`, fuori da questa cartella apposta: **non caricarlo su GitHub**.
   - Per averlo sull'iPhone mandalo a te stesso via AirDrop o email, oppure importalo dal computer aprendo l'indirizzo lì.
4. Sempre in **Casa** premi **Invia il link di invito** e mandalo all'altra persona, per esempio su WhatsApp.

**L'altra persona**

1. Apre il link in Safari ed entra direttamente nella stessa casa.

**Tutti e due**

1. In Safari premete **Condividi → Aggiungi alla schermata Home**.
2. Da quel momento l'app si apre dall'icona a tutto schermo, come un'app normale.

## Offerte di Coop ed Esselunga

Ogni mattina GitHub fa girare da solo il programma `offerte/aggiorna_offerte.py`. Il programma:

- legge il volantino Coop.fi di **Firenze Novoli** (PDF) e le offerte online di **Esselunga di via Di Novoli**;
- salva tutto in `offerte.json`.

L'app usa queste offerte in due modi:

- nella proposta del menù preferisce i piatti con ingredienti in offerta;
- nella lista della spesa segna i prodotti scontati con 🏷️.

**Prima attivazione** (una volta sola):

1. Carica su GitHub anche la cartella `offerte` e la cartella `.github`.
2. Nel repository apri la scheda **Actions**. Se GitHub chiede di abilitare i workflow, conferma.
3. Clicca **Aggiorna offerte** → **Run workflow** → **Run workflow**. Dopo un paio di minuti `offerte.json` si aggiorna. Da quel momento l'aggiornamento è automatico ogni mattina.

**Cambiare negozio:** apri `offerte/aggiorna_offerte.py` su GitHub (icona della matita) e modifica le due righe `COOP_NEGOZIO` ed `ESSELUNGA_NEGOZIO`. In cima al file è spiegato dove trovare i codici.

**Limiti:**

- Le offerte vengono lette dai siti dei due supermercati senza un accordo con loro. Se cambiano il sito, la lettura può smettere di funzionare: nell'app compare "non letto" accanto al negozio.
- Dal PDF Coop si ricavano bene i nomi e gli sconti, ma non i prezzi, che nel PDF sono impaginati in modo confuso.

## Domande frequenti

- **E senza rete, al supermercato?** Potete spuntare la lista anche offline. Le modifiche si sincronizzano appena torna la connessione.
- **Cosa succede se cambio telefono?** Apri di nuovo il link di invito. Il codice è visibile anche in **Casa**.
- **Come aggiorno l'app?** Su GitHub carica il nuovo `index.html` al posto del vecchio. I dati non si toccano.
- **Cosa è cambiato rispetto alla versione su Claude?** Le proposte di menù non usano più l'intelligenza artificiale. Scelgono tra le vostre ricette e l'archivio veg, rispettando diete, allergie, varietà e stagionalità.
- **Quanto costa?** Niente: il piano gratuito di Firebase (Spark) basta e avanza per due persone.
- **Vedo "Database non raggiungibile".** Il messaggio dice cosa manca. Di solito l'accesso Anonimo non è attivo, oppure c'è un valore sbagliato in `firebase-config.js`, oppure le regole non sono state pubblicate.
