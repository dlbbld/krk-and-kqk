"""The coordinator's few actions inside the reviewer account. Everything goes through `sudo -n -u reviewer`."""
import hashlib
import subprocess

PYTHON = '/usr/local/bin/python3'    # Python 3.12.8 with python-chess 1.11.1, the same for reviewer and coordinator
ENV = ['/usr/bin/env', '-i', 'HOME=/Users/reviewer', 'USER=reviewer', 'LOGNAME=reviewer', 'SHELL=/bin/zsh',
       'LANG=en_US.UTF-8', 'PATH=/Users/reviewer/.cargo/bin:/usr/local/bin:/usr/bin:/bin:/opt/homebrew/bin']


def reviewer(args, **options):
    return subprocess.run(['sudo', '-n', '-u', 'reviewer', *args], cwd='/tmp', **options)


def text(args):
    done = reviewer(args, capture_output=True, text=True)
    return (done.stdout + done.stderr).strip()


def local_sha(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def sha(path):
    done = reviewer(['/usr/bin/shasum', '-a', '256', path], capture_output=True, text=True)
    return done.stdout.split()[0] if done.returncode == 0 and done.stdout else None


def exists(path):
    return reviewer(['/bin/test', '-e', path]).returncode == 0


def entries(folder):
    done = reviewer(['/bin/ls', '-A', folder], capture_output=True, text=True)
    return done.stdout.split('\n')[:-1] if done.returncode == 0 else None


def files(folder):
    """The regular files below a folder of the reviewer account; none if the folder is absent."""
    done = reviewer(['/usr/bin/find', folder, '-type', 'f'], capture_output=True, text=True)
    return sorted(line for line in done.stdout.splitlines() if line) if done.returncode == 0 else []


def read(path):
    """The bytes of one file of the reviewer account; empty if it cannot be read."""
    done = reviewer(['/bin/cat', path], capture_output=True)
    return done.stdout if done.returncode == 0 else b''


def mkdir(path):
    reviewer(['/bin/mkdir', '-p', path], check=True)


def put(source, destination):
    """Copy one coordinator file into the reviewer account and require the same bytes there."""
    with open(source, 'rb') as stream:
        reviewer(['/usr/bin/tee', destination], stdin=stream, stdout=subprocess.DEVNULL, check=True)
    if sha(destination) != local_sha(source):
        raise SystemExit(f'STOPPED: {destination} differs from {source} after the copy')


def snapshot(folder, destination):
    """Copy a reviewer folder to the coordinator, without Rust build folders."""
    pack = subprocess.Popen(['sudo', '-n', '-u', 'reviewer', '/usr/bin/tar', '-C', folder, '--exclude', 'target', '-cf', '-', '.'],
                            cwd='/tmp', stdout=subprocess.PIPE)
    unpack = subprocess.run(['/usr/bin/tar', '-C', str(destination), '-xf', '-'], stdin=pack.stdout)
    pack.stdout.close()
    if pack.wait() or unpack.returncode:
        raise SystemExit(f'STOPPED: could not copy {folder}')


def remove_run_path(path, own):
    """Remove a path this run created. `own` lists the only paths that may be removed."""
    if path not in own or path.count('/') < 4 or not path.startswith('/Users/reviewer/'):
        raise SystemExit(f'STOPPED: refusing to remove {path}')
    reviewer(['/bin/rm', '-rf', path], check=True)


def end_processes(folder):
    """End the reviewer account's processes whose command line names `folder`; the coordinator cannot signal them directly."""
    reviewer(['/usr/bin/pkill', '-TERM', '-u', 'reviewer', '-f', folder], capture_output=True)
