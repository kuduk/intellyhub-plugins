# File Plugin v1.0.0 📁

Plugin completo per operazioni sui file e directory in IntellyHub. Supporta tutte le operazioni fondamentali del file system: lettura, scrittura, copia, spostamento, eliminazione, listing directory e creazione cartelle.

## ✨ Caratteristiche

- ✅ **Lettura file** con supporto encoding multipli
- ✅ **Scrittura file** con modalità append/overwrite
- ✅ **Copia e spostamento** file con creazione directory automatica
- ✅ **Eliminazione sicura** file e directory
- ✅ **Listing directory** con pattern matching e ricerca ricorsiva
- ✅ **Verifica esistenza** file e directory
- ✅ **Creazione directory** con supporto per strutture nested
- ✅ **Parsing JSON automatico** per file di configurazione
- ✅ **Sostituzione variabili** nei percorsi con `{variabile}`
- ✅ **Timestamp automatico** per nomi file dinamici
- ✅ **Gestione errori robusta** con logging dettagliato

## 📦 Installazione

```yaml
# plugins.yaml
dependencies:
  - file>=1.0.0
```

```bash
python -m package_manager install
```

## 🚀 Utilizzo Base

### Lettura File

```yaml
read_config:
  state_type: "file"
  action:
    read:
      path: "/config/settings.json"
      parse_json: true
  output: "config_data"
  transition: "process_config"
```

### Scrittura File

```yaml
write_log:
  state_type: "file"
  action:
    write:
      path: "/logs/automation_{timestamp}.log"
      content: "Automation started at {timestamp}"
      mode: "w"
  output: "log_result"
  transition: "continue"
```

### Copia File con Backup

```yaml
backup_file:
  state_type: "file"
  action:
    copy:
      source: "{config_dir}/important.json"
      destination: "{backup_dir}/important_backup_{timestamp}.json"
  output: "backup_result"
  transition: "verify_backup"
```

## 📖 Operazioni Supportate

### 1. Read - Lettura File

Legge il contenuto di un file con supporto per diversi encoding e parsing automatico JSON.

```yaml
action:
  read:
    path: "/path/to/file.txt"          # Percorso file (obbligatorio)
    encoding: "utf-8"                  # Encoding (opzionale, default: utf-8)
    parse_json: false                  # Parse come JSON (opzionale, default: false)
```

**Output:** Contenuto del file (stringa o oggetto se parse_json=true)

### 2. Write - Scrittura File

Scrive contenuto in un file, creando automaticamente le directory padre se necessario.

```yaml
action:
  write:
    path: "/path/to/output.txt"        # Percorso file (obbligatorio)
    content: "Contenuto da scrivere"   # Contenuto (obbligatorio)
    encoding: "utf-8"                  # Encoding (opzionale, default: utf-8)
    mode: "w"                          # Modalità: 'w' o 'a' (opzionale, default: w)
```

**Funzionalità avanzate:**
- **Timestamp automatico:** Aggiunge `{timestamp}` alle variabili se non presente
- **Risoluzione variabili:** Risolve `{variabile}` dal contenuto
- **Serializzazione JSON:** Converte automaticamente dict/list in JSON

**Output:** Messaggio di conferma con percorso file

### 3. Copy - Copia File

Copia un file da una posizione a un'altra, creando le directory di destinazione se necessario.

```yaml
action:
  copy:
    source: "/path/to/source.txt"      # File sorgente (obbligatorio)
    destination: "/path/to/dest.txt"   # Destinazione (obbligatorio)
```

**Output:** Messaggio di conferma della copia

### 4. Move - Spostamento File

Sposta un file da una posizione a un'altra.

```yaml
action:
  move:
    source: "/path/to/source.txt"      # File sorgente (obbligatorio)
    destination: "/path/to/dest.txt"   # Destinazione (obbligatorio)
```

**Output:** Messaggio di conferma dello spostamento

### 5. Delete - Eliminazione

Elimina un file o una directory (con tutto il contenuto).

```yaml
action:
  delete:
    path: "/path/to/delete"            # Path da eliminare (obbligatorio)
```

**Output:** Messaggio di conferma dell'eliminazione

### 6. List - Listing Directory

Lista il contenuto di una directory con supporto per pattern matching e ricerca ricorsiva.

```yaml
action:
  list:
    path: "/path/to/directory"         # Directory da listare (obbligatorio)
    pattern: "*.txt"                   # Pattern di filtraggio (opzionale, default: *)
    recursive: true                    # Ricerca ricorsiva (opzionale, default: false)
```

**Output:** Array di percorsi relativi dei file trovati

### 7. Exists - Verifica Esistenza

Verifica se un file o directory esiste e restituisce informazioni dettagliate.

```yaml
action:
  exists:
    path: "/path/to/check"             # Path da verificare (obbligatorio)
```

**Output:** 
```json
{
  "exists": true,
  "type": "file",          # "file" o "directory"
  "path": "/path/to/check"
}
```

### 8. Mkdir - Creazione Directory

Crea una directory con supporto per la creazione ricorsiva delle directory padre.

```yaml
action:
  mkdir:
    path: "/path/to/new/directory"     # Directory da creare (obbligatorio)
    parents: true                      # Crea directory padre (opzionale, default: true)
```

**Output:** Messaggio di conferma della creazione

## 🔧 Esempi Avanzati

### Workflow Completo di Backup

```yaml
variables:
  source_dir: "/project/data"
  backup_dir: "/backup"
  date: "2024-01-15"

states:
  check_source:
    state_type: "file"
    action:
      exists:
        path: "{source_dir}"
    output: "source_exists"
    transition: "create_backup_dir"

  create_backup_dir:
    state_type: "file"
    action:
      mkdir:
        path: "{backup_dir}/{date}"
        parents: true
    output: "mkdir_result"
    transition: "list_files"

  list_files:
    state_type: "file"
    action:
      list:
        path: "{source_dir}"
        pattern: "*.json"
        recursive: true
    output: "files_to_backup"
    transition: "process_files"

  # ... continua con la logica di backup
```

### Elaborazione File JSON

```yaml
states:
  read_config:
    state_type: "file"
    action:
      read:
        path: "/config/app.json"
        parse_json: true
    output: "config"
    transition: "process_config"

  write_report:
    state_type: "file"
    action:
      write:
        path: "/reports/report_{timestamp}.json"
        content: "{processed_results}"  # Oggetto Python → JSON automatico
    output: "report_file"
    transition: "finish"
```

### Monitoraggio Directory

```yaml
states:
  scan_directory:
    state_type: "file"
    action:
      list:
        path: "/watch/folder"
        pattern: "*.*"
        recursive: false
    output: "current_files"
    transition: "compare_files"

  check_new_files:
    state_type: "file"
    action:
      exists:
        path: "/watch/folder/new_file.txt"
    output: "file_check"
    transition: "process_if_exists"
```

## 🔄 Gestione delle Variabili

Il plugin supporta la sostituzione automatica delle variabili in tutti i percorsi e contenuti:

```yaml
variables:
  user: "john"
  project: "automation"
  environment: "production"

states:
  create_user_dir:
    state_type: "file"
    action:
      mkdir:
        path: "/projects/{project}/users/{user}/{environment}"
    transition: "setup_complete"
```

### Timestamp Automatico

Se non presente nelle variabili, viene aggiunto automaticamente un timestamp nel formato `YYYYMMDD_HHMMSS`:

```yaml
write_log:
  state_type: "file"
  action:
    write:
      path: "/logs/app_{timestamp}.log"
      content: "Log started at {timestamp}"
```

## ⚠️ Gestione Errori

Il plugin gestisce automaticamente vari scenari di errore:

- **File non trovato:** Restituisce `None` e logga l'errore
- **Permessi insufficienti:** Logga l'errore e restituisce `None`
- **Directory non esistenti:** Crea automaticamente le directory padre per write/copy/move
- **JSON malformato:** Logga l'errore di parsing e restituisce `None`
- **Path non validi:** Valida i percorsi prima dell'operazione

## 🛡️ Sicurezza

- **Validazione path:** Tutti i percorsi vengono validati
- **Creazione sicura directory:** Usa `os.makedirs` con `exist_ok=True`
- **Gestione encoding:** Supporto per diversi encoding per evitare errori di decodifica
- **Logging completo:** Tutte le operazioni sono loggate per audit

## 📊 Performance

- **Operazioni atomiche:** Ogni operazione è atomica
- **Gestione memoria:** Lettura efficiente anche per file grandi
- **Pattern matching:** Usa `pathlib.Path.glob()` per performance ottimali
- **Cache-friendly:** Non mantiene stati tra le esecuzioni

## 🔗 Integrazione

Perfetto per integrare con altri plugin:

```yaml
# Con LLM Agent
process_file_content:
  state_type: "llm_agent"
  provider: "openai"
  messages:
    - role: "user"
      content: "Analizza questo contenuto: {file_content}"
  output: "analysis"
  transition: "save_analysis"

save_analysis:
  state_type: "file"
  action:
    write:
      path: "/analysis/result_{timestamp}.md"
      content: "{analysis}"
```

## 🤝 Contributi

Questo plugin è parte del core di IntellyHub. Per miglioramenti o bug report:

- 🐛 [Report Bug](https://github.com/kuduk/intellyhub-plugins/issues)
- 💡 [Feature Request](https://github.com/kuduk/intellyhub-plugins/discussions)

## 📄 Licenza

MIT License - Vedi file LICENSE per dettagli.

---

**Sviluppato con ❤️ dal team IntellyHub**