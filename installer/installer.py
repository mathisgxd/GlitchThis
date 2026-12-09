import requests
import os
import zipfile
import io
import subprocess

def install(installation_path: str, token: str, run_when_finished: bool = True):
    gt_path = f"{installation_path}/GlitchThis"

    release = requests.get(
        f"https://api.github.com/repos/mathisgxd/GlitchThis/releases/latest"
    ).json()

    asset = next(a for a in release["assets"] if a["name"].endswith(".zip"))

    response = requests.get(asset["browser_download_url"])
    response.raise_for_status()

    if os.path.exists(gt_path):
        os.rmdir(gt_path)

    os.mkdir(gt_path)

    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        archive.extractall(installation_path)

    with open(f"{gt_path}/BotBase/.token", "w") as tokenfile:
        tokenfile.write(token)

    if run_when_finished:
        try:
            subprocess.Popen([f"{gt_path}/GlitchThis.exe"])
        except:
            pass

    print(f"Installed version: {release['tag_name']}")