"""Build a portable source/data handoff, excluding credentials/runtime state."""
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]


def package():
    output = ROOT/'submission/TrialGreenifier_professor_package.zip'
    output.parent.mkdir(exist_ok=True)
    paths = subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
    excluded = {'.git','.venv','venv','instance','__pycache__','.pytest_cache','submission'}
    included = []
    with ZipFile(output,'w',compression=ZIP_DEFLATED,compresslevel=9) as archive:
        for relative in sorted(set(paths)):
            path = Path(relative)
            if any(part in excluded for part in path.parts) or path.name=='.env':
                continue
            if path.name.startswith('.env.') and path.name!='.env.example':
                continue
            source = ROOT/path
            if not source.is_file() or source.is_symlink():
                continue
            info = ZipInfo('TrialGreenifier/'+path.as_posix(),date_time=(2026,12,2,0,0,0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info,source.read_bytes())
            included.append(path.as_posix())
    with ZipFile(output) as archive:
        assert archive.testzip() is None
        required = ['app.py','db.py','charts.py','seed.py','requirements.txt','PROFESSOR_README.md','professor.env.example','sql/TrialGreenifier_demo_dump.sql','data/demo_snapshot/manifest.json']
        for path in required:
            assert archive.read('TrialGreenifier/'+path)==(ROOT/path).read_bytes()
        assert not any('/.venv/' in p or '/instance/' in p or p.endswith('/.env') for p in archive.namelist())
    print(f'Created {output.name}: {len(included)} files, {output.stat().st_size} bytes')


if __name__=='__main__':
    package()
