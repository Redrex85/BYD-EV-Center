## 1.1.2-beta - Fix scadenza tagliando: la data salvata conta davvero

- **Tagliando: data e km non si escludevano**: se salvavi solo la data di scadenza, il pannello continuava a mostrare (e notificare) anche la scadenza a chilometraggio, ricavata dall'ultimo tagliando. Ora, con una data salvata e nessun km esplicito, conta solo la data.
- **Se hai salvato sia km sia data**, quale dei due conta lo decide l'impostazione «Tagliando: scadenza per km o data» in Configura (prima l'impostazione non veniva letta nel calcolo).
- **Nessun dato salvato**: resta la stima a km dall'ultimo intervento, come prima. Il cambio gomme non cambia (km e data restano entrambi).
- Aggiunto test automatico sul calcolo delle scadenze (5 casi: sola data, soli km, entrambi per modalità, stima, gomme).
- **Fix avvio integrazione**: un blocco di testi in olandese/croato rimasto nel porting faceva fallire il caricamento del coordinator (`KeyError: 'nl'`); ora le lingue non previste dal twin vengono ignorate.

## 1.1.1-beta - Fix etichetta menu "BYD Veicolo" e "Pronto per partire"

- **Voce di menu "BYD Veicolo" mostrava "Pronto per partire"**: chiave i18n `nav_p12` duplicata nel pannello (l'ultima vinceva nell'oggetto JS); la seconda occorrenza è ora `nav_p13`, corretta in tutte e 5 le lingue.
- **Pagina "Pronto per partire" senza traduzione**: mancava la chiave `nav_p13` (entrambe le pagine usavano `nav_p12`), ora presente in IT/EN/FR/ES/DE.
- **Tile "Pronto per partire" in Panoramica apriva la pagina sbagliata**: il pulsante puntava a `p12` (BYD Veicolo) invece di `p13`, corretto.
- **Stile riepilogo "Dati" nella pagina "Pronto per partire"**: selettore CSS ancora su `#p12` dopo il cambio di numero pagina, spostato su `#p13`.

## 1.1.0-beta - Carica intelligente, ore economiche, notifiche con pulsanti

Versione beta. Provata con test automatici (Home Assistant 2025.11, wallbox e prezzi simulati) e aprendo il pannello in un browser con un Home Assistant simulato: **non** su auto, wallbox, telefoni o servizi di prezzo veri

### Da sapere prima di aggiornare

- **La carica intelligente parte in modalità Prova**: calcola il piano e lo confronta con le ricariche vere, senza comandare la wallbox. Il programma a orario funziona come prima finché non scegli «Attiva» in Automazioni.
- **Con «Attiva» il programma a orario è di riserva**: vale solo finché le partenze non sono state imparate o la batteria non è leggibile. Una carica avviata a mano fuori dalle ore del piano viene fermata: per caricare subito usa «Carica ora».
- **Le notifiche hanno pulsanti che comandano la ricarica** (solo con `notify.mobile_app_…` e con i comandi della wallbox configurati). Chi riceve la notifica può usarli.
- **Fasce F1/F2/F3**: se le compili tutte e tre, dal salvataggio in poi valgono anche per il costo delle ricariche a casa, se non c'è un sensore del prezzo. Le ricariche già registrate non cambiano.

### Carica intelligente

- Decide quando caricare per la prossima partenza: orario ed energia vengono dai viaggi degli stessi giorni della settimana, più la riserva. Si arriva almeno alla carica minima (50%, modificabile) e al massimo all'obiettivo di ricarica.
- Finisce mezz'ora prima della partenza. Sotto il 20% parte subito, fino al 20%.
- Il piano si rifà ogni quarto d'ora e quando cambiano batteria, spina, prezzi o impostazioni. Accensioni e pause durano almeno mezz'ora, salvo quando il tempo non basta.
- Se la wallbox non risponde ci sono al massimo tre tentativi, uno ogni 15 minuti, poi un avviso. Con un pulsante di avvio e nessuna lettura dalla wallbox il tentativo è uno solo, perché un secondo potrebbe spegnerla.
- Non ferma mai una ricarica fuori casa né quella di un'altra auto (spina staccata). Di giorno, con il bilanciamento solare acceso, non interrompe una carica in corso sotto l'obiettivo.
- La GSE resta sopra al piano: le ore senza potenza per almeno 6 A non vengono scelte.
- Il registro «Piano e ricariche vere» mette a confronto energia e costo previsti con quelli reali.

### Ore economiche

- Nuovo campo «Prezzi delle prossime ore»: Nord Pool, Tibber, Octopus Energy, ENTSO-e, EPEX Spot, Prezzi PUN e sensori simili, a ore o a quarti d'ora.
- Nuovi prezzi per le fasce F1, F2 e F3, con le festività nazionali.
- I prezzi non ancora pubblicati si stimano dal giorno prima e sono segnati come stimati. Se la scala dei prezzi non è riconoscibile, le ore si scelgono lo stesso ma il costo non viene mostrato.

### Notifiche con pulsanti

- «Carica ora», «Salta stanotte» e «Porta al 100%» negli avvisi di partenza e di batteria bassa. Dopo la scelta arriva una conferma con «Annulla».
- Con la carica intelligente attiva e l'auto collegata, all'ora dell'avviso di partenza arriva il piano della notte.
- «Salta stanotte» vale fino a mezzogiorno e ferma anche il programma a orario. «Porta al 100%» vale una volta sola: alza anche il limite di carica dell'auto, se configurato, e poi lo rimette com'era.
- Le stesse azioni sono nel servizio `byd_ev_center.smart_action` e nel pannello.

### Pannello ridisegnato e correzioni a ricarica, dati e permessi

Versione beta. Provata con test automatici (Home Assistant 2025.11 ed entità simulate) e aprendo pannello e card in un browser Chromium con un Home Assistant simulato: **non** su auto, wallbox o cloud BYD veri, né con la mappa e i grafici ApexCharts veri.

### Da sapere prima di aggiornare (pannello ridisegnato)

- **Fai prima un backup** di Home Assistant (i dati dell'integrazione sono in `.storage`). Con una sola auto puoi salvare in più un file con il servizio `byd_ev_center.export_data`; con più auto non basta, perché nella versione precedente i file delle diverse auto hanno lo stesso nome e possono sovrascriversi.
- **Alcuni servizi sono riservati agli amministratori**: `reset_counters`, `delete_charge`, `delete_trip`, `delete_maintenance`, `export_data`, `export_trips_csv`, `import_data`, `set_notify_texts`, `create_dashboard`, `set_auto_state`. Una chiamata fatta da un utente non amministratore viene rifiutata; le automazioni avviate senza un utente continuano a funzionare. Lo stesso vale per i pulsanti (entità `button`) Esporta CSV e i tre Reset premuti da un utente non amministratore; «Chiudi viaggio» resta libero. Una pressione rifiutata aggiorna comunque l'ora di ultima pressione del pulsante: non usarla come innesco di un'automazione.
- **Con più auto serve `entry_id`** nelle chiamate ai servizi (nella schermata Azioni è il campo «Auto»). Senza, la chiamata viene rifiutata invece di agire su tutte. Vale anche per le automazioni e per le vecchie dashboard YAML. La card senza `entry_id` non sempre riesce a ricavarlo: in quel caso aggiungilo alla card.
- **Comandi solo su entità mappate o di quest'auto**: clacson, luci, A/C, avvio e stop carica, comandi wallbox e limite di corrente non usano più nomi predefiniti né «la prima entità simile». Se compare «non mappato», scegli l'entità in Configura.
- **Ricerca di via e paese (OpenStreetMap)**: ora è spenta se l'opzione non è mai stata salvata. Se nella tua configurazione risulta già attiva (di norma perché salvata con il valore predefinito di prima) **resta attiva**: se non la vuoi, spegnila in Configura, sezione «Avanzate» → «Via e paese in viaggi e ricariche».
- **Interruttori delle notifiche**: se in Configura «Notifica avvio», «Notifica fine» o «Promemoria batteria bassa» sono spenti, al primo avvio i relativi interruttori si spengono, anche se li avevi lasciati accesi dalla dashboard.
- **Programma clima**: ora viene eseguito davvero. **I programmi già salvati e attivi partiranno** dopo l'aggiornamento: controllali. Il tipo `promemoria` di `set_schedule`, che non veniva mai eseguito, ora dà errore.
- **Scadenze**: una scadenza superata risulta scaduta, con giorni (o km) negativi nei sensori. Le date passate di bollo e assicurazione già salvate diventano ricorrenti ogni anno e una notifica elenca le date originali: se una è davvero scaduta, correggila. Una revisione con data passata risulta scaduta.
- **I valori sbagliati già registrati non vengono corretti in automatico**, tranne i nomi tradotti dei tipi di ricarica e di intervento (viaggi, ricariche, costi, righe doppie nella cronologia posizione, storico di Home Assistant). Controllali e, se serve, modificali o eliminali.
- **Target di carica BYD**: se la versione precedente l'aveva lasciato abbassato, rimettilo a mano; il ripristino automatico vale solo per gli abbassamenti fatti da questa versione.
- **Importazione e valori dalla dashboard**: «Importa» sostituisce i dati dell'auto (prima ne salva un backup). Il valore di un'entità scelto dalla dashboard resta finché non cambi la stessa opzione in Configura.
- **Aggiornamento automatico (esempio)**: la vecchia automazione «auto update» installava gli aggiornamenti da sola. Il nuovo `examples/aggiornamento_automatico.yaml` avvisa soltanto; se avevi importato la vecchia, sostituiscila o eliminala.
- **Card**: è stata rimossa la copia duplicata in `www/`. Se una risorsa Lovelace punta a `/local/byd-ev-center/byd-ev-center-card.js`, usa `/byd_ev_center/www/byd-ev-center-card.js`.

### Nuovo aspetto

- **La giornata** in Panoramica: una striscia da 8 ore fa a 20 ore avanti con soste, viaggi (km), ricariche (kWh) e, tratteggiati, la fine della ricarica, la carica programmata e la prossima partenza prevista. Sotto c'è lo stesso contenuto come elenco.
- In cima, una frase dice che cosa sta facendo l'auto. Prima ancora vengono gli avvisi, in ordine: batteria bassa, gomme, dati non aggiornati, scadenze. Ognuno apre la pagina che lo risolve.
- Menu in cinque gruppi (Adesso, Ricarica, Viaggi, Auto e costi, Imposta), in basso sul telefono.
- «Extra» ora si chiama **Analisi consumi**. Alcuni blocchi sono nella pagina a cui appartengono: consumo da fermo e autonomia reale in Salute batteria, costo e prezzo mensili in Ricariche, risparmio e CO2 in Risparmi, scadenze in Manutenzione.
- «Chiudi viaggio» ed «Esporta CSV» sono in Viaggi, non più in Impostazioni. «Chiudi viaggio» compare con un viaggio in corso e chiede conferma.
- Accessibilità: contrasti verificati nei cinque temi, scuri e chiari; comandi raggiungibili da tastiera; il focus e i campi non salvati restano al loro posto quando arrivano dati nuovi; nessuno scorrimento orizzontale da 320 px in su e con il testo al 200%.
- «Ferma carica» in Panoramica ferma la wallbox di casa solo se l'auto è a casa e la wallbox non dice di essere ferma; con la posizione sconosciuta, solo se la wallbox dichiara di caricare. Altrimenti usa il pulsante dell'auto.
- Un comando verso un dispositivo non disponibile lo dice e non viene inviato. Prima il pannello poteva scrivere «Carica fermata» senza averla fermata.
- I decimali seguono ovunque la lingua o la scelta di Impostazioni: alcuni valori avevano sempre la virgola.
- Card ridisegnata coi colori del tema di Home Assistant. Nuova opzione facoltativa `tap_action`: `navigate` con `navigation_path` per aprire una pagina, `none` per non fare nulla. Le card già configurate funzionano senza modifiche.

### Ricarica, wallbox e clima

- Quando lo stop abbassa il target BYD, il valore scelto da te viene ricordato e rimesso all'avvio successivo, a spina staccata o quando lo stop non serve più. Con l'auto fuori casa il target non viene toccato (posizione sconosciuta = a casa).
- Uno stop senza effetto viene ripetuto ogni 5 minuti.
- La corrente della wallbox è decisa in un solo punto: non supera il più basso tra limite GSE, riduzione di bilanciamento casa, massimo impostato e massimo della wallbox, e non scende sotto 6 A.
- Il bilanciamento casa agisce anche con la GSE attiva (solo per ridurre) e la riduzione resta dopo un riavvio o con il sensore casa non disponibile.
- La pausa GSE esiste solo se la GSE ha fermato una carica in corso o impedito l'avvio programmato: un picco di consumi con l'auto solo collegata non lascia pause e non ritarda la carica notturna. Staccando la spina (a wallbox ferma) la pausa decade; se succede dentro la fascia di ricarica e il programma di ricarica è acceso, la carica resta dovuta e riparte ricollegando, con le stesse condizioni della ripresa.
- Ripresa dopo una pausa: in fascia di ricarica e con la casa sotto soglia da 30 minuti. I 30 minuti si contano a ogni lettura, anche fuori fascia: se sono già passati, la carica riparte subito all'orario. Un avvio programmato senza pausa parte all'orario se in quel momento c'è margine per 6 A; se non c'è, resta in attesa e parte dopo 30 minuti sotto soglia. L'attesa vale fino a fine fascia anche se spina o posizione si aggiornano dopo mezzanotte (almeno 5 minuti dopo la conferma).
- L'avvio programmato non preme un pulsante di avvio se la wallbox sta già erogando (un pulsante a impulso la spegnerebbe).
- Sensori della wallbox lenti: con la GSE attiva ogni avvio parte da 6 A e, per 5 minuti dopo un cambio di corrente, finché la casa resta entro la soglia la GSE non alza, non abbassa e non ferma. Limite noto: con un sensore di potenza in ritardo di 5 minuti o più, l'avvio e lo stop ogni mezz'ora possono ripresentarsi.
- Un avvio rimandato dalla GSE aspetta la spina: non viene speso su una wallbox vuota e, appena colleghi l'auto, lascia 5 minuti alla wallbox per partire da sola.
- Lo stop GSE a fine finestra di ricarica non lascia più una pausa che faceva ripartire la carica la sera dopo, anche in un giorno escluso.
- Rendimento di ricarica: senza l'opzione impostata valeva 0,9% invece di 90% e le stime di fine ricarica erano circa 100 volte più lunghe.
- Limite noto, come nelle versioni precedenti: se colleghi l'auto dopo l'orario di avvio e la casa era sotto soglia, l'avvio di quel giorno è già stato usato e la carica non parte da sola. Collegala prima, o avviala a mano.
- Pausa e conteggio dei 30 minuti sono ricordati dopo un riavvio. Con il sensore del consumo casa non disponibile il conteggio non parte né si azzera.
- Se la GSE non riesce a fermare la wallbox, abbassa la corrente a 6 A; senza un comando di stop lo dice in una notifica (al massimo una al giorno).
- Con la wallbox che eroga, il ciclo completo gira a ogni lettura anche se l'auto non risulta ancora in carica.
- Una pausa della wallbox che prevede di riprendere non divide più la ricarica in due, e l'intervallo fermo non viene contato come energia erogata.
- Programma clima: un avvio al giorno, nei giorni scelti, entro 15 minuti dall'orario, col pulsante/switch A/C o in mancanza con l'entità climate. Un orario che non esiste per l'ora legale slitta di un'ora.
- Climatizzatore: risulta non disponibile se non lo è la sorgente, si aggiorna subito, funziona con sorgenti senza accensione/spegnimento diretti e rispetta unità e limiti di temperatura.
- **W per ampere** (GSE e bilanciamento): 230 per le nuove installazioni monofase, 690 per il trifase. Le installazioni esistenti non cambiano: se sei in monofase e leggi 690, impostalo a 230. La configurazione rifiuta una corrente «a carico alto» oltre la potenza del contatore; nelle Opzioni un 690 salvato vale come trifase, quindi se sei in monofase e il modulo rifiuta, imposta 230. Con il sensore di potenza della wallbox il trifase viene anche riconosciuto dalla misura, dopo 5 minuti di letture coerenti con un valore cambiato dopo l'ultimo cambio di corrente (lo stesso valore ripubblicato non conta). Limite noto: in trifase senza sensore di potenza della wallbox, la riduzione di bilanciamento casa usa ancora il valore della GSE (230 se non modificato).

### Dati, viaggi e scadenze

- Importazione: backup automatico prima di sostituire, ripristino anche dei contatori, file di versioni precedenti o con campi mancanti accettati, contatori km riallineati se il file è di un'altra auto. Un contachilometri solo rinominato, o l'integrazione BYD reinstallata, viene riconosciuto; un sensore senza identità nel registro di Home Assistant, se rinominato, conta come un'altra auto. Se lo stesso nome passa a un'altra integrazione, valgono nome e chilometri. Il file contiene solo un'impronta dell'identità del sensore, non il VIN in chiaro.
- I file esportati includono un identificativo dell'auto nel nome; l'esportazione CSV crea due file (viaggi e ricariche) e neutralizza le formule nei testi.
- ID doppi di ricariche, viaggi e manutenzioni rinumerati.
- I servizi rifiutano date e numeri non validi invece di salvarli. Una data di scadenza cambiata in Configura ora ha effetto; una cancellata col servizio non ritorna.
- «Chilometri all'attivazione = 0» conta davvero tutti i km: possono cambiare km totali e confronto con la termica.
- Con il cloud BYD non raggiungibile dopo un riavvio restano gli ultimi SoC, km e autonomia validi, senza falso avviso di batteria allo 0%. SoC, km o autonomia mai letti dall'installazione non compaiono più come 0: i sensori kWh in batteria, kWh totali, km/kWh risultano sconosciuti.
- Date e orari seguono il fuso di Home Assistant.
- La cronologia posizione sopravvive ai riavvii senza aggiungere righe doppie.
- **CO2 evitata**: l'auto termica conta i km dall'attivazione, come i risparmi. Prima usava tutto il contachilometri ma solo le ricariche registrate: il totale era gonfiato e ora scende. Con «Chilometri all'attivazione = 0» restano tutti i km, e contano anche i kWh dichiarati.
- **Pronto per partire**: carica necessaria e avviso serale «Auto pronta per domani» si calcolano sul giorno della prossima partenza. Prima usavano i km tipici di oggi: prima di un giorno di viaggio lungo poteva risultare pronta un'auto da caricare. L'avviso serale arriva solo se domani è prevista una partenza.
- Il prossimo tagliando si calcola dall'ultimo tagliando: prima anche una riparazione o un cambio gomme lo spostavano in avanti.

### Privacy, permessi e affidabilità

- Le coordinate GPS non sono più negli attributi dei sensori di viaggi e ricariche (restano nei dati salvati e nell'export; il tracker dell'auto continua a mostrare la posizione attuale). Quanto già registrato dal database di Home Assistant non viene cancellato.
- La zona casa non viene inviata a OpenStreetMap; dopo un rifiuto o un errore le richieste si fermano per un po'.
- Un errore in notifiche, scadenze o ricerca indirizzi non blocca più carica programmata, bilanciamento e GSE. Nuovo sensore diagnostico «Problema aggiornamento».
- Le notifiche non rallentano più l'aggiornamento (abbandonate dopo 10 secondi senza risposta).
- Meno scritture su disco durante la carica (dopo un arresto brusco si possono perdere gli ultimi minuti) ed elenchi voluminosi esclusi dal database di Home Assistant.

### Pannello, card e configurazione

- ✅ compare solo se il comando riesce, altrimenti viene mostrato l'errore di Home Assistant.
- Con più auto il pannello non prende più dati dalle entità di un'altra: può comparire «—» dove prima c'era un valore.
- Azzeramenti ed eliminazioni chiedono conferma; gli utenti non amministratori non vedono i comandi riservati.
- Card: energia di oggi letta dal sensore giusto (mostrava sempre 0); con dati mancanti compare «—» invece di «unknown» e batteria 0% rossa; funziona anche con Home Assistant in una lingua diversa dall'italiano.
- Spina: letta anche dall'entità mappata in Configura e dai sensori dell'auto; gli stati di errore, sconosciuto e `not_connected` non risultano più «Collegata», `plugged_waiting_for_charge` sì.
- Automazioni: «Riepilogo giornaliero» e «Avviso pronto per partire» agiscono sugli interruttori veri.
- Ricariche: una modifica si può annullare e cambiare pagina non crea più un doppione; totale, ricerca e giorno scelto usano tutto l'archivio esposto (ultime 500 ricariche), non le 30 righe mostrate. In Panoramica «Ultima ricarica» non segue più il filtro della pagina Ricariche.
- Risparmi e Manutenzione: la riga Totale torna, i totali del solo carburante sono indicati come tali, «da installazione» conta solo le ricariche registrate, con il confronto manutenzione spento il bollo non raddoppia più il netto.
- Manutenzione: un modulo vuoto non registra più un intervento da 0 €; un'assicurazione senza data non risulta in scadenza oggi.
- **Rinnova assicurazione** (pannello, servizio e dashboard): i mesi si aggiungono alla scadenza se è futura, altrimenti a oggi. Prima partivano sempre da oggi, anche nelle automazioni.
- Tipi di ricarica e di intervento salvati sempre in italiano, qualunque sia la lingua del pannello: prima, fuori dall'italiano, non venivano riconosciuti nei totali. Quelli già registrati tradotti (es. «Home», «Service») vengono corretti all'avvio e all'importazione; i nomi scritti da te restano invariati.
- Impostazioni: servizio di notifica e preavviso mostrano il valore reale e dove si cambia (prima il campo non aveva effetto). «Esporta CSV» dice che i file finiscono in `config/byd_ev_center_export`.
- Senza wallbox, ricariche o letture dell'auto il pannello non mostra più zeri o stime inventate.
- Il pannello si aggiorna al massimo una volta al secondo, non cancella i campi non ancora salvati e non carica font da Google.
- Testi ed URL provenienti da entità e configurazione vengono filtrati prima di essere mostrati; kWh e consumi non compaiono più come valuta; corretti l'orario «07:60» e diversi testi di notifica.
- Cambiare in Configura prezzi, capacità, obiettivo, orari e soglie aggiorna le entità corrispondenti.
- La dashboard generata non viene più riscritta per intero: si aggiorna solo la scheda del pannello, le modifiche fatte a mano restano. Corretta la creazione automatica su Home Assistant 2025.11.
- Tutti i servizi hanno campi guidati e tradotti; rimuovendo l'ultima auto i servizi spariscono.

### Progetto

- Workflow GitHub con permessi minimi e azioni fissate a una versione precisa; la validazione ora esegue i test.

## 1.0.13 - Obiettivo ricarica unico, wallbox, ricariche, multi-auto e vampire drain

- **Obiettivo di ricarica unico**: fermo carica, stime e ripresa GSE usano sempre `number.*_obiettivo_ricarica`; la programmazione non ha più un SoC separato (come Renault 1.2.6-beta4).
- **Corrente e tensione wallbox configurabili**: nuovi campi opzionali in Configura → Wallbox, con override `wallbox_current`/`wallbox_voltage` per il pannello (issue Renault #24).
- **Tabella ricariche**: kWh e potenza media mostrati con le unità giuste (kWh/kW) invece della valuta; la modifica di una ricarica conserva l'ora originale quando cambia solo la data; `update_charge` ricalcola `ora_fine` e potenza media.
- **Costi casa senza pinza rete**: senza un sensore di rete valido si paga tutto (niente fotovoltaico gratis) e riparazione una tantum delle ricariche Casa rimaste a 0 € (`_repair_home_costs`).
- **Multi-auto**: la card riceve l'`entry_id` e il registro entità risolve solo le entità della propria auto (niente più entità dell'altra vettura).
- **Vampire drain**: riferimento SoC da fermo stabile, calo differito alla riaccensione distribuito sui giorni toccati, sottratto dal viaggio appena aperto e persistito (`vamp_ref`).

Porting Renault 1.2.6-beta4 e 1.2.6-beta5.

## 1.0.16-beta - Avvio carica all'orario scelto e costo con tariffe dinamiche

- **Avvio della ricarica programmata all'orario scelto**: l'early-exit del ciclo è orario ma gli orari scelti sono al minuto: se il primo poll dell'ora cadeva prima dell'orario (23:02 contro 23:05) la ricarica non partiva affatto. Programmazione e riepilogo ora girano anche nei cicli saltati (azioni idempotenti via contatori `sched_start_*`/`last_summary`).
- **Costo ricarica con tariffe dinamiche**: con Octopus/Nord Pool il prezzo cambia dentro la stessa sessione, quindi il costo è integrato campione per campione (potenza × tempo reale al prezzo di quell'istante), con ripartizione rete/fotovoltaico da `min(wallbox, prelievo rete)`. L'energia mai campionata va all'ultimo prezzo noto; se l'integrale supera il misurato il costo viene scalato. Senza campioni si ricade sul calcolo classico.
- Nuovi self-check `tools/test_costing.py` e `tools/test_schedule_guard.py`; nuovo modulo puro `costing.py`.
- README: corretta la semantica di `install_odo` (`0` = dall'inizio vita auto, `1` = dal giorno d'installazione, `>=100` = km alla data d'acquisto).

Porting Renault 1.2.3 e 1.2.4-beta.

## 1.0.15-beta - - **Prezzo casa live (opzionale)**: nuovo campo `Sensore prezzo energia casa` in Configura → Prezzi energia. Se configurato, il pannello usa il valore in tempo reale al posto del prezzo fisso per i costi e il risparmio.
- **Fix grafico che sparisce**: le card ApexCharts (km, wallbox) vengono ricreate quando il pannello ricostruisce la shadow DOM, invece di restare agganciate a un elemento rimosso.
- **Pagina «Pronto per partire»**: nuova vista con stato/apprendimento del giorno tipico, settimana tipo, prossima partenza, kWh mancanti, SoC target, avvisi serali/carica ora, spina e modalità shadow.
- **Doppio emoji rimosso** dalla voce di menu.

Porting Renault 1.2.1-beta e 1.2.2-beta.


## 1.0.14-beta - Notifiche a orario affidabili

- **Fix notifiche perse con auto ferma**: l'aggiornamento usciva in anticipo quando nessun dato cambiava, saltando i controlli a orario (riepilogo giornaliero, promemoria scadenze, avviso partenza). Ora il ciclo completo gira almeno una volta all'ora.
- Orario regolabile per **Riepilogo giornaliero** e **Scadenze**: nuovo campo orario accanto allo switch nella pagina Automazioni (entit? `time` dedicate, il valore in opzioni resta solo il default).
- Le automazioni che ricaricano l'integrazione partono **spente** di default.

## 1.0.13-beta - Porting 1.1.43-1.1.47 del riferimento

- **Partenze apprese**: nuovi sensori `Uso Tipico` (km del giorno tipico,
  partenza prevista, fonte `learned`/`reserve`/`away`, campioni, kWh mancanti
  e SoC target) e notifiche "Auto pronta per domani" / "Carica ora", con
  orario configurabile (default 21:00), riserva km configurabile e switch
  `notify_ready`. Le statistiche usano p80/mediana sugli ultimi 8 campioni
  dello stesso giorno della settimana (minimo 3) e moduli puri senza Home
  Assistant (`departures.py`, `tools/test_departures.py`).
- **Shadow mode**: nuovo sensore `Accordo Shadow Mode` e log dei quarti
  d'ora intenzione vs realtà. Solo validazione: nessun comando alla wallbox.
  Persistenza e export/import dello storico `shadow`.
- **Unità e visualizzazione**: Impostazioni riunisce palette e lingua in
  "🎨 Aspetto e lingua" e aggiunge "📐 Unità e visualizzazione": km/mi,
  EUR/GBP con tasso manuale, separatore decimali. Solo visualizzazione del
  pannello: sensori, recorder e storico restano in km/€. Simboli reali €/£,
  fallback `—`, nessun `?` o `€€`.
- **`install_odo` e risparmi**: `0` = tutti i km dell'odometro (modalità
  `birth`), `1` = cattura una volta all'attivazione, `≥100` = baseline
  manuale. I totali e il carburante usano i km determinati da `install_odo`;
  `da_installazione` espone km/termica/elettrica/differenza. `d_carb` non
  sottrae più le ricariche dichiarate (riga separata). `€/km`, `€/100km`,
  badge `kWh/100km` in archivio e `risp_netto_tot` corretti.
- **Scadenze e notifiche**: non arrivano più avvisi km-scadenza se restano
  km mancanti anche con `giorni=0`; la notifica di avvio ricarica usa il
  nome auto configurato invece della capacità.
- **Verifiche**: moduli puri con self-check, `tools/check_status.py` con
  controlli [70]/[71], `py_compile`, `node --check`, diff chiavi i18n = 0.

## 1.0.12 - Release: correzioni della segnalazione di @PedroHA2026

Stessi cinque fix della gemella Renault (1.1.42). Segnalazione di **@PedroHA2026**: pannello con Home Assistant in lingua non italiana, potenza della pinza di misura in W, wallbox senza sensori, import storico senza km.

- **Pannello vuoto con Home Assistant in lingua diversa dall'italiano**: le entità hanno il nome tradotto, quindi HA crea `sensor.<dispositivo>_last_charge` invece di `..._ultima_ricarica`; il pannello costruiva gli id a mano e mostrava "—" su ricariche, viaggi, risparmi e zone. Ora gli id si leggono dal **registro entità** (lingua-indipendente), con un dizionario per le chiavi storiche del pannello. In italiano il comportamento non cambia.
- **Potenza wallbox mostrata in kW anche con il sensore in W**: una pinza da 11,5 W appariva come "11,5 kW". Ora l'unità (`W`/`kW`/`MW`) viene normalizzata sul valore della tile "Potenza adesso" e nei valori derivati.
- **Configura → Wallbox**: anche "Potenza istantanea" e "Stato della wallbox" sono opzionali. Un setup con la sola pinza di misura non resta più bloccato (etichette aggiornate in tutte le 5 lingue).
- **Ricarica manuale con km**: nuovo campo `km` nel form e nei servizi `add_manual_charge` / `update_charge`; le ricariche importate portano i loro km e il confronto risparmi non li ignora più (con soli costi importati, risparmio e CO₂ diventavano negativi).
- **Km dall'installazione**: una baseline di 1 km (default di "km all'attivazione") faceva contare **tutto** l'odometro al box "da quando usi l'integrazione". Ora i valori sotto 100 km non sono considerati una scelta e valgono i km davvero tracciati.

Grazie a **@PedroHA2026** per la segnalazione e per aver indicato dove intervenire.

# Changelog

## 1.0.9 - Porting 1.1.35-1.1.38 del riferimento

- **Archivio viaggi**: di default è espanso solo l'ultimo mese presente in archivio (prima restavano aperti tutti tranne il mese precedente); gli anni restano contenitori aperti e l'apertura manuale viene ricordata.
- **Toast tradotti**: la traduzione del DOM è stata estratta in `_trText()` e applicata anche ai toast, che prima restavano in italiano in ogni lingua.
- **~30 stringhe del pannello** che erano letterali italiani ora passano dalle tabelle (IT/EN/FR/ES/DE) e 29 voci nuove in UI2 (esiti azioni, rimandi "Configura → …", "Archivio viaggi vuoto", "Fascia di temperatura", "km mancanti", "TOTALE", "sess", "gg", "giorni", "FV/Bat/Pub").
- **Plurali**: nuova `_pl()` (singolare/plurale corretto nei contatori: "1 viaggio / 2 viaggi", "1 giorno / 5 giorni").
- **Geocoding**: il backfill non è più una tantum (prima si fermava dopo 120 viaggi + 40 ricariche e il resto restava in italiano); la lingua viene marcata solo se il toponimo è stato davvero aggiornato.
- **Options flow**: unità `€/anno` e `gg`, giorni della settimana, opzione `data` e opzione `Custom` del modello seguono la lingua di Home Assistant; fix unità `?` → `€` sulla spesa pre-integrazione.
- **Foto auto**: sostituire `auto.png` si vede subito senza ricaricare l'integrazione.

## 1.0.8 - 2026-11-14

Porta delle modifiche 1.1.29 → 1.1.34 del progetto di riferimento:

- **Vampire drain onesto**: il calo da fermo conta solo se non c'è carica, il
  viaggio non è in corso e l'odometro è noto e immobile fra due letture;
  `VAMP_RATE_MAX` da 3.0 a 1.0 %/h (prima contava anche la guida lenta:
  "oggi 4%, mese 44%").
- **Foto auto personalizzata**: se esiste `/config/www/byd-ev-center/auto.png`
  la dashboard la usa al posto dell'immagine del modello, con mtime come
  cache-busting; il pannello ripiega sul modello in caso di errore.
- **Toponimi nella lingua di Home Assistant**: Nominatim riceve
  `accept-language` dalla lingua di HA, la cache geocoding è per lingua e i
  viaggi/ricariche salvano `geo_lang`: al cambio lingua vengono rigeocodificati
  (anche quelli vecchi, con throttle ~1 req/s).
- **Testi residui del pannello tradotti** (messaggi di tabelle/grafici vuoti,
  toast, tooltip "Elimina/Modifica", etichette notifiche, interruttori):
  ~49 voci nuove in UI2 + frase "Fuori" in PHRASES per i testi composti
  (tabella Rotte: "Fuori → Fuori" ora si traduce per intero).

## 1.0.7 - 2026-11-12

- Porta delle modifiche 1.1.28/1.1.29 del progetto di riferimento:
  - pagina Automazioni: riquadro "Notifiche — attiva/disattiva" con gli
    interruttori di riepilogo giornaliero, avvio/fine ricarica e batteria bassa;
  - pagina Impostazioni compatta: card più dense, Esporta/Importa dati dentro
    "Reset & export" (la card Backup dati separata è sparita), Zone ricariche,
    Palette, Lingua e Notifiche su un solo rigo (grid g4), pulsanti di prova
    con etichette emoji tradotte;
  - CSS `.g4` + media query e classe `.compact`.
- (Il gate `notify_end` sulla fine ricarica era già in 1.0.6.)

## 1.0.6 - 2026-11-12

- Pannello, card Notifiche: i pulsanti di prova ora hanno le etichette con
  emoji (come nel progetto di riferimento) e, accanto a ciascuno, un
  interruttore per attivare o disattivare quella singola notifica.
- Nuovi switch: `Notifica Scadenze`, `Notifica Bilanciamento Casa`,
  `Notifica Bilanciamento Solare` e `Notifica GSE`. Ogni notifica ora è
  controllabile singolarmente; la fine ricarica rispetta `Notifica Fine
  Ricarica` (prima era sempre inviata) e il bilanciamento solare non dipende
  più dallo switch di avvio ricarica.
- Etichette dei 10 pulsanti di prova tradotte in it/en/fr/es/de.

## 1.0.5 - 2026-11-12

- Nuovo riepilogo giornaliero nativo: una notifica la sera (dopo le 21) con km,
  kWh consumati, costo stimato, consumo e costo/km del giorno. Si abilita con lo
  switch "Riepilogo Giornaliero".
- Nuovo servizio `byd_ev_center.test_notification` (`tipo`:
  cs, cc, lb, sum, dead, bal, sol, gse_stop, gse_go, auto_start) per inviare una
  notifica di prova con i testi correnti.
- Pannello: nella card Notifiche (Impostazioni) 10 pulsanti di prova, uno per
  tipo di notifica.
- `services.test_notification` + `entity.switch.notify_daily` tradotti in
  it/en/fr/es/de.

## 1.0.4 - 2026-11-12

- Fix pannello: `_drawByd` chiamava `this._t(...)` ma `_t` è una funzione di
  modulo, non un metodo → `TypeError: this._t is not a function` e pannello in
  errore. Ora usa `_t(...)`.

## 1.0.3 - 2026-11-12

- Eliminati gli avvisi di deprecazione del `climate`: usati
  `_attr_native_temperature_unit`, `native_current_temperature` e
  `native_target_temperature` (le vecchie proprietà smettono di funzionare da
  Home Assistant 2027.11).

## 1.0.2 - 2026-11-12

- Fix **errore di configurazione** all'apertura della dashboard: le risorse
  Lovelace ora vengono lette sia dal formato dict (Home Assistant recente) sia
  dall'oggetto (versioni precedenti); prima, su HA recente, il pannello non
  veniva registrato e la card risultava sconosciuta.
- Pannello e card registrati **prima** della creazione della dashboard, così la
  prima apertura trova subito gli asset.

## 1.0.1 - 2026-11-12

- Icona e logo custom: ovale rosso con wordmark **EV** inclinato, nello stile
  del marchio originale ma distinto.
- Asset `brand/` aggiornati (icon 256/512, logo 652/1307 px).

## 1.0.0 - 2026-11-12

Prima release di **BYD EV Center**.

- Integrazione HACS `byd_ev_center` derivata da Renault EV Center.
- Wizard di configurazione con sezione **Dati BYD**: rileva automaticamente le
  entità dell'integrazione `byd_vehicle` tramite `translation_key`.
- Selezione modello (Dolphin Surf, Dolphin, Atto 2, Atto 3, Atto 3 EVO, Seal,
  Seal U, Sealion 7, Tang, Custom) con foto dedicata e capacità batteria
  precompilata. L'opzione `Auto` usa il modello letto dal cloud.
- Nuovi sensori informativi: veicolo, potenza batteria, consumo medio e ultimi
  50 km, tempo di ricarica residuo, temperature abitacolo/esterna, pressioni
  pneumatici.
- Nuovi binary sensor: connessione, blocco, porte, finestrini, veicolo acceso.
- Dashboard e pannello con nuova pagina **BYD Veicolo**.
- Interfaccia multi-lingua: italiano, inglese, francese, spagnolo, tedesco.
- Tabelle WLTP e capacità batteria aggiornate ai modelli BYD Europa.
