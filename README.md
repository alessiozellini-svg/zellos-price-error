# Zello's Price Error

Radar gratuito e sperimentale: controlla alcuni canali Telegram pubblici di offerte e inoltra al tuo bot i post che contengono un link Amazon.it e indicano uno sconto pari o superiore all'80% (o due prezzi che sembrano indicare tale riduzione).

## Limiti importanti
- Non scandisce tutto Amazon.it: controlla solo i canali pubblici elencati in `radar.py`.
- Non verifica lo storico prezzi e non certifica errori di prezzo. La percentuale viene stimata dal testo del post.
- La lettura delle pagine Telegram può smettere di funzionare se il sito cambia.
- GitHub Actions esegue il controllo circa ogni 6 ore; gli orari possono slittare.
- Prima di comprare verifica prezzo finale, venditore, spedizione e disponibilità su Amazon.

## Configurazione
1. Crea un repository GitHub pubblico e carica i file mantenendo la cartella `.github/workflows`.
2. In Settings → Secrets and variables → Actions → New repository secret crea:
   - `TELEGRAM_BOT_TOKEN`: token nuovo del bot, generato con BotFather.
   - `TELEGRAM_CHAT_ID`: chat ID della conversazione privata con il bot.
3. Apri Actions, abilita i workflow se richiesto, seleziona `Radar offerte Amazon` e premi `Run workflow`.

Per trovare il chat ID: apri il bot su Telegram, premi Avvia e inviagli un messaggio. Poi visita nel browser `https://api.telegram.org/bot<TOKEN>/getUpdates` sostituendo `<TOKEN>` con il token nuovo. Cerca `chat` → `id`. Non condividere l'URL o il token.
