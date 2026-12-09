import requests
import os
import zipfile
import io
import subprocess

def install(installation_path: str, token: str, run_when_finished: bool = True):
    installation_path = f"{installation_path}/GlitchThis"

    release = requests.get(
        f"https://api.github.com/repos/mathisgxd/GlitchThis/releases/latest"
    ).json()

    asset = next(a for a in release["assets"] if a["name"].endswith(".rar"))

    response = requests.get(asset["browser_download_url"])
    response.raise_for_status()

    if os.path.exists(installation_path):
        os.rmdir(installation_path)

    os.mkdir(installation_path)

    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        archive.extractall(installation_path)

    with open(f"{installation_path}/BotBase/.token", "w") as tokenfile:
        tokenfile.write(token)

    if run_when_finished:
        try:
            subprocess.Popen([f"{installation_path}/GlitchThis.exe"])
        except:
            pass

    print(f"Installed version: {release['tag_name']}")