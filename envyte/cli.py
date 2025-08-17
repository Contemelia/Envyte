from json import loads, dumps
from pathlib import Path
from sys import argv, executable, exit
from subprocess import run as subprocess_run

from .core import auto_load_environment_variables



HISTORY_PATH = Path.home() / ".envyte.json"





def load_history():
    
    if HISTORY_PATH.exists():
        try:
            return loads(HISTORY_PATH.read_text())
        except Exception:
            return {}
    return {}


def save_history(history):
    
    try:
        HISTORY_PATH.write_text(dumps(history, indent = 2))
    except Exception as error:
        print(f"lazy-env: Warning - could not save history: {error}")


def save_last_run(file_path: Path):
    
    history = load_history()
    project_path = str(Path.cwd().resolve())
    history[project_path] = str(file_path.resolve())
    save_history(history)



def get_last_run():
    
    history = load_history()
    project_path = str(Path.cwd().resolve())
    saved_file = history.get(project_path)
    if saved_file:
        saved_path = Path(saved_file)
        if saved_path.exists():
            return saved_path
    return None



def run():
    
    # Case 1: When the command is specified
    if len(argv) > 1:
        target = Path(argv[1])
        
        if target.exists() and target.suffix == '.py':
            save_last_run(target)
            auto_load_environment_variables()
            subprocess_run([executable, str(target)] + argv[2:])
        
        else:
            auto_load_environment_variables()
            subprocess_run(argv[1:])
        
        return

    # Case 2: No command → detect what to run
    # discover python files, ignoring packaging scripts like setup.py
    python_files = [p for p in Path.cwd().glob("*.py") if p.name.lower() != "setup.py"]

    if len(python_files) == 1:
        found_script = python_files[0]
    elif len(python_files) > 1:
        found_script = get_last_run()
        if not found_script:
            candidates = ["main.py", "app.py", "server.py"]
            found_script = next((Path(c) for c in candidates if Path(c).exists()), None)
    else:
        found_script = None

    if not found_script:
        print("Envyte: No script specified and no last/known entrypoint found.")
        print("Usage: envyte [command] or envyte python your_script.py")
        exit(1)

    save_last_run(found_script)
    auto_load_environment_variables()
    subprocess_run([executable, str(found_script)])
