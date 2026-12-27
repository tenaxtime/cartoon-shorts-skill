"""The small parts this skill gets for itself (numpy, pillow, ffmpeg), kept in its own "parts" folder. The Python on this computer is not changed."""
import importlib, os, subprocess, sys, sysconfig
DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'parts', f'{sys.implementation.cache_tag}-{sysconfig.get_platform()}')   # one folder for each Python, they cannot share
if DIR not in sys.path: sys.path.append(DIR)   # last, so parts that are already on this computer are used first

def get(names):   # None when it worked, otherwise the end of what pip said
    def pip(*a):
        try: r = subprocess.run([sys.executable, '-m', *a], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600, env={**os.environ, 'PIP_USER': '0', 'PYTHONUTF8': '1'}); return r.returncode, r.stdout.decode('utf-8', 'replace').strip()
        except subprocess.TimeoutExpired: return 1, 'the download took longer than 10 minutes'
        except OSError as e: return 1, str(e)
    ask = ('pip', 'install', '--target', DIR, '--upgrade', '--only-binary', ':all:', '--no-input', '--disable-pip-version-check', '--quiet', *names)
    bad, said = pip(*ask)
    if bad and 'No module named pip' in said: pip('ensurepip', '--user'); bad, said = pip(*ask)
    importlib.invalidate_caches(); sys.path_importer_cache.pop(DIR, None)
    return said[-500:] or 'no reason given' if bad else None
