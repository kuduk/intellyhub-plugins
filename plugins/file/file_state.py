import logging
import os
import json
import shutil
from pathlib import Path
from .base_state import BaseState

logger = logging.getLogger(__name__)

class FileState(BaseState):
    """
    Stato per operazioni sui file: lettura, scrittura, copia, spostamento, eliminazione.
    Utile per automazioni che devono manipolare file system.
    """
    state_type = "file"
    
    def __init__(self, name, state_config, global_context):
        super().__init__(name, state_config, global_context)

    def execute(self, variables):
        logger.debug(f"Esecuzione dello stato 'file' {self.name} con configurazione: {self.state_config}")

        output = None
        action = self.state_config.get("action", {})

        try:
            if "read" in action:
                output = self._read_file(action["read"], variables)
            elif "write" in action:
                output = self._write_file(action["write"], variables)
            elif "copy" in action:
                output = self._copy_file(action["copy"], variables)
            elif "move" in action:
                output = self._move_file(action["move"], variables)
            elif "delete" in action:
                output = self._delete_file(action["delete"], variables)
            elif "list" in action:
                output = self._list_directory(action["list"], variables)
            elif "exists" in action:
                output = self._check_exists(action["exists"], variables)
            elif "mkdir" in action:
                output = self._create_directory(action["mkdir"], variables)
            else:
                logger.error(f"Azione non riconosciuta nello stato file: {action}")
                output = None

        except Exception as e:
            logger.error(f"Errore durante l'operazione file: {e}")
            output = None

        # Gestione dell'output per le variabili
        output_key = self.state_config.get("output")
        if output_key and output is not None:
            variables[output_key] = output

        return self.state_config.get("transition")

    def _read_file(self, config, variables):
        """Legge il contenuto di un file"""
        file_path = self.format_recursive(config["path"], variables)
        encoding = config.get("encoding", "utf-8")
        
        logger.info(f"Lettura file: {file_path}")
        
        if not os.path.exists(file_path):
            logger.error(f"File non trovato: {file_path}")
            return None
            
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
            
        # Se specificato, prova a parsare come JSON
        if config.get("parse_json", False):
            try:
                content = json.loads(content)
            except json.JSONDecodeError as e:
                logger.error(f"Errore parsing JSON: {e}")
                return None
                
        return content

    def _write_file(self, config, variables):
        """Scrive contenuto in un file"""
        from datetime import datetime
        
        # Aggiungi timestamp alle variabili se non presente
        if 'timestamp' not in variables:
            variables['timestamp'] = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        file_path = self.format_recursive(config["path"], variables)
        content = self.format_recursive(config["content"], variables)
        encoding = config.get("encoding", "utf-8")
        mode = config.get("mode", "w")  # 'w' per sovrascrivere, 'a' per appendere
        
        logger.info(f"Scrittura file: {file_path}")
        
        # Crea le directory padre se non esistono
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # Se il contenuto è una stringa che rappresenta una variabile, prova a risolverla
        if isinstance(content, str) and content.startswith('{') and content.endswith('}') and content.count('{') == 1 and content.count('}') == 1:
            var_name = content[1:-1].strip()  # Rimuovi le parentesi graffe e spazi
            # Verifica che sia solo un nome di variabile semplice (no espressioni complesse)
            if var_name.isidentifier() and var_name in variables:
                content = variables[var_name]
        
        # Se il contenuto è un dict/list, convertilo in JSON
        if isinstance(content, (dict, list)):
            content = json.dumps(content, indent=2, ensure_ascii=False)
            
        with open(file_path, mode, encoding=encoding) as f:
            f.write(content)
            
        return f"File scritto: {file_path}"

    def _copy_file(self, config, variables):
        """Copia un file"""
        source = self.format_recursive(config["source"], variables)
        destination = self.format_recursive(config["destination"], variables)
        
        logger.info(f"Copia file da {source} a {destination}")
        
        if not os.path.exists(source):
            logger.error(f"File sorgente non trovato: {source}")
            return None
            
        # Crea le directory padre se non esistono
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        
        shutil.copy2(source, destination)
        return f"File copiato da {source} a {destination}"

    def _move_file(self, config, variables):
        """Sposta un file"""
        source = self.format_recursive(config["source"], variables)
        destination = self.format_recursive(config["destination"], variables)
        
        logger.info(f"Spostamento file da {source} a {destination}")
        
        if not os.path.exists(source):
            logger.error(f"File sorgente non trovato: {source}")
            return None
            
        # Crea le directory padre se non esistono
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        
        shutil.move(source, destination)
        return f"File spostato da {source} a {destination}"

    def _delete_file(self, config, variables):
        """Elimina un file o directory"""
        path = self.format_recursive(config["path"], variables)
        
        logger.info(f"Eliminazione: {path}")
        
        if not os.path.exists(path):
            logger.warning(f"Path non trovato: {path}")
            return f"Path non esistente: {path}"
            
        if os.path.isfile(path):
            os.remove(path)
            return f"File eliminato: {path}"
        elif os.path.isdir(path):
            shutil.rmtree(path)
            return f"Directory eliminata: {path}"

    def _list_directory(self, config, variables):
        """Lista il contenuto di una directory"""
        path = self.format_recursive(config["path"], variables)
        pattern = config.get("pattern", "*")
        recursive = config.get("recursive", False)
        
        logger.info(f"Lista directory: {path}")
        
        if not os.path.exists(path):
            logger.error(f"Directory non trovata: {path}")
            return None
            
        path_obj = Path(path)
        
        if recursive:
            files = list(path_obj.rglob(pattern))
        else:
            files = list(path_obj.glob(pattern))
            
        # Converti in stringhe relative
        result = [str(f.relative_to(path_obj)) for f in files]
        
        return result

    def _check_exists(self, config, variables):
        """Verifica se un file o directory esiste"""
        path = self.format_recursive(config["path"], variables)
        
        logger.info(f"Verifica esistenza: {path}")
        
        exists = os.path.exists(path)
        
        if exists:
            if os.path.isfile(path):
                return {"exists": True, "type": "file", "path": path}
            elif os.path.isdir(path):
                return {"exists": True, "type": "directory", "path": path}
        
        return {"exists": False, "path": path}

    def _create_directory(self, config, variables):
        """Crea una directory"""
        path = self.format_recursive(config["path"], variables)
        parents = config.get("parents", True)
        
        logger.info(f"Creazione directory: {path}")
        
        if parents:
            os.makedirs(path, exist_ok=True)
        else:
            os.mkdir(path)
            
        return f"Directory creata: {path}"
