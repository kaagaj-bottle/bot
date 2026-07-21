import subprocess


def get_anydesk_alias():
    cmd = r'"C:\Program Files (x86)\AnyDesk\AnyDesk.exe" --get-alias'
    result = subprocess.check_output(cmd, text=True)
    return result.strip()
