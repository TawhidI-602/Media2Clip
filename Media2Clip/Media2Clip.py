import os
import sys
import json
import re
import shutil
import subprocess
from pathlib import Path

# ---------- Dependency Setup ----------

def install_package(package):
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pip",
            "install",
            "--upgrade",
            package
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

try:
    from colorama import Fore, Style, init
    init()
except ImportError:
    install_package("colorama")
    from colorama import Fore, Style, init
    init()

try:
    import yt_dlp
except ImportError:
    install_package("yt-dlp")
    import yt_dlp

# ---------- App ----------

APP_NAME = "Media2Clip"
VERSION = "1.0"

if os.name == "nt":
    CONFIG_DIR = Path(
        os.getenv("APPDATA")
    ) / APP_NAME
else:
    CONFIG_DIR = Path.home() / f".{APP_NAME}"

CONFIG_FILE = CONFIG_DIR / "config.json"

BANNER = r"""
  __  __          _ _       ____   ____ _ _       
 |  \/  | ___  __| (_) __ _|___ \ / ___| (_)_ __  
 | |\/| |/ _ \/ _` | |/ _` | __) | |   | | | '_ \ 
 | |  | |  __/ (_| | | (_| |/ __/| |___| | | |_) |
 |_|  |_|\___|\__,_|_|\__,_|_____|____|_|_| .__/ 
                                          |_|    

              Media2Clip
        Universal Media Utility
               v1.0
"""

def default_download_folder():
    return str(
        Path.home()
        /
        "Downloads"
        /
        APP_NAME
    )

DEFAULT_CONFIG = {
    "download_folder": default_download_folder(),
    "check_updates": True
}

# ---------- Utilities ----------

def clear():
    os.system(
        "cls" if os.name == "nt" else "clear"
    )

def pause():
    input(
        "\nPress Enter to continue..."
    )

def save_config(config):
    CONFIG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        CONFIG_FILE,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            config,
            f,
            indent=4
        )

def load_config():

    if not CONFIG_FILE.exists():
        save_config(
            DEFAULT_CONFIG
        )

        return DEFAULT_CONFIG.copy()

    try:
        with open(
            CONFIG_FILE,
            "r",
            encoding="utf-8"
        ) as f:
            return json.load(f)

    except:
        save_config(
            DEFAULT_CONFIG
        )

        return DEFAULT_CONFIG.copy()

def ensure_folder(folder):

    try:
        Path(folder).mkdir(
            parents=True,
            exist_ok=True
        )

        return True

    except PermissionError:
        return False

def has_command(command):
    return shutil.which(command) is not None
    
# ---------- Startup Checks ----------

def startup_screen(message, status=""):
    print(
        Fore.WHITE +
        f"\n{message}"
        +
        Style.RESET_ALL
    )

    if status:
        print(status)

def check_dependencies(config):

    clear()

    print(
        Fore.WHITE +
        BANNER +
        Style.RESET_ALL
    )

    print(
        "\nChecking system...\n"
    )

    print(
        "[✓] Python detected"
    )

    print(
        "[✓] Color support"
    )

    if not has_command("yt-dlp"):

        print(
            Fore.YELLOW +
            "[!] Installing yt-dlp..."
            +
            Style.RESET_ALL
        )

        install_package(
            "yt-dlp"
        )

    print(
        "[✓] yt-dlp ready"
    )

    if not has_command("ffmpeg"):

        print(
            Fore.RED +
            "\n[!] FFmpeg not found."
            +
            Style.RESET_ALL
        )

        print(
            "\nFFmpeg is required for MP4 output."
        )

        print(
            "Download:"
        )

        print(
            "https://ffmpeg.org/download.html"
        )

        pause()

        return False

    print(
        "[✓] FFmpeg ready"
    )

    if not ensure_folder(
        config["download_folder"]
    ):

        print(
            Fore.YELLOW +
            "\nDownload folder blocked."
            +
            Style.RESET_ALL
        )

        print(
            "Switching to Downloads folder."
        )

        config[
            "download_folder"
        ] = default_download_folder()

        ensure_folder(
            config["download_folder"]
        )

        save_config(
            config
        )

    print(
        "[✓] Download folder ready"
    )

    if config.get(
        "check_updates",
        True
    ):

        try:
            subprocess.run(
                [
                    "yt-dlp",
                    "-U"
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )

        except:
            pass

    print(
        Fore.GREEN +
        "\nReady."
        +
        Style.RESET_ALL
    )

    return True


def first_setup(config):

    if CONFIG_FILE.exists():
        return config

    clear()

    print(
        Fore.WHITE +
        BANNER +
        Style.RESET_ALL
    )

    print(
        "\nFirst time setup"
    )

    print(
        "\nDownload location:"
    )

    print(
        "1. Downloads folder (recommended)"
    )

    print(
        "   " +
        DEFAULT_CONFIG[
            "download_folder"
        ]
    )

    print(
        "\n2. Program folder"
    )

    print(
        "3. Custom folder"
    )

    choice = input(
        "\nChoice: "
    ).strip()

    if choice == "2":

        config[
            "download_folder"
        ] = str(
            Path.cwd()
            /
            "Downloads"
        )

    elif choice == "3":

        folder = input(
            "\nFolder path: "
        ).strip()

        if folder:
            config[
                "download_folder"
            ] = folder

    if not ensure_folder(
        config["download_folder"]
    ):

        config[
            "download_folder"
        ] = default_download_folder()

        ensure_folder(
            config["download_folder"]
        )

    save_config(
        config
    )

    return config


# ---------- Validation ----------

def valid_url(url):

    return re.match(
        r"^https?://",
        url
    ) is not None


def valid_time(value):

    if value.isdigit():
        return True

    return re.match(
        r"^\d+:\d{1,2}(:\d{1,2})?$",
        value
    ) is not None


def to_seconds(value):

    if value.isdigit():
        return int(value)

    parts = [
        int(x)
        for x in value.split(":")
    ]

    if len(parts) == 2:

        return (
            parts[0] * 60
            +
            parts[1]
        )

    if len(parts) == 3:

        return (
            parts[0] * 3600
            +
            parts[1] * 60
            +
            parts[2]
        )

    return 0


# ---------- Progress ----------

class Progress:

    def hook(self, data):

        if data["status"] == "downloading":

            percent = data.get(
                "_percent_str",
                "0%"
            )

            speed = data.get(
                "_speed_str",
                "?"
            )

            eta = data.get(
                "_eta_str",
                "?"
            )

            bar = self.bar(
                percent
            )

            print(
                Fore.WHITE +
                f"\r[{bar}] {percent} "
                f"{speed} ETA {eta}".ljust(80)
                +
                Style.RESET_ALL,
                end="",
                flush=True
            )

        elif data["status"] == "finished":

            print()

            print(
                Fore.WHITE +
                "Processing..."
                +
                Style.RESET_ALL
            )


    def bar(self, percent):

        try:

            value = float(
                percent.replace(
                    "%",
                    ""
                )
            )

        except:

            value = 0

        width = 30

        filled = int(
            width *
            value /
            100
        )

        return (
            "█" * filled
            +
            "-"
            *
            (
                width -
                filled
            )
        )
        
# ---------- Download ----------

def clean_name(name):

    for char in '<>:"/\\|?*':
        name = name.replace(
            char,
            ""
        )

    name = name.strip()

    if not name:
        return "%(title)s"

    return name


def get_filename():

    name = input(
        "\nFile name (blank = original): "
    ).strip()

    if not name:
        return "%(title)s"

    return clean_name(
        name
    )


def download_video(config):

    clear()

    print(
        Fore.WHITE +
        BANNER +
        Style.RESET_ALL
    )

    url = input(
        "\nMedia URL: "
    ).strip()

    if not valid_url(url):

        print(
            Fore.RED +
            "\nInvalid URL."
            +
            Style.RESET_ALL
        )

        pause()
        return

    print(
        "\n1. Full video"
    )

    print(
        "2. Clip"
    )

    mode = input(
        "\nChoice: "
    ).strip()

    section = None

    if mode == "2":

        print(
            "\nTime examples:"
        )

        print(
            "90"
        )

        print(
            "1:30"
        )

        print(
            "1:53:11"
        )

        start = input(
            "\nStart time: "
        ).strip()

        end = input(
            "End time: "
        ).strip()

        if (
            not valid_time(start)
            or
            not valid_time(end)
        ):

            print(
                Fore.RED +
                "\nInvalid time format."
                +
                Style.RESET_ALL
            )

            pause()
            return

        if to_seconds(start) >= to_seconds(end):

            print(
                Fore.RED +
                "\nEnd time must be after start."
                +
                Style.RESET_ALL
            )

            pause()
            return

        section = (
            to_seconds(start),
            to_seconds(end)
        )

    filename = get_filename()

    output = str(
        Path(
            config["download_folder"]
        )
        /
        (
            filename
            +
            ".%(ext)s"
        )
    )

    progress = Progress()

    options = {
        "format": "bv*+ba/b",
        "merge_output_format": "mp4",
        "prefer_ffmpeg": True,
        "outtmpl": output,
        "progress_hooks": [
            progress.hook
        ],
        "quiet": False,
        "no_warnings": True,
        "noprogress": True,
        "logger": None
    }

    if section:

        options[
            "download_ranges"
        ] = yt_dlp.utils.download_range_func(
            None,
            [
                (
                    section[0],
                    section[1]
                )
            ]
        )

    print()

    print(
        Fore.WHITE +
        "Preparing download..."
        +
        Style.RESET_ALL
    )

    try:

        with yt_dlp.YoutubeDL(
            options
        ) as ydl:

            ydl.download(
                [url]
            )

        print(
            Fore.GREEN +
            "\nDownload complete!"
            +
            Style.RESET_ALL
        )

        print(
            "\nSaved to:"
        )

        print(
            config[
                "download_folder"
            ]
        )

    except Exception as error:

        print(
            Fore.RED +
            "\nDownload failed:"
            +
            Style.RESET_ALL
        )

        print(
            error
        )

    pause()


# ---------- Settings ----------

def settings(config):

    while True:

        clear()

        print(
            Fore.WHITE +
            BANNER +
            Style.RESET_ALL
        )

        print(
            "\nSettings"
        )

        print(
            "\nCurrent folder:"
        )

        print(
            config[
                "download_folder"
            ]
        )

        print(
            "\n1. Change folder"
        )

        print(
            "2. Reset folder"
        )

        print(
            "3. Toggle updates"
        )

        print(
            "4. Back"
        )

        choice = input(
            "\nChoice: "
        ).strip()


        if choice == "1":

            folder = input(
                "\nNew folder: "
            ).strip()

            if folder:

                if ensure_folder(
                    folder
                ):

                    config[
                        "download_folder"
                    ] = folder

                    save_config(
                        config
                    )

                else:

                    print(
                        Fore.RED +
                        "\nFolder blocked."
                        +
                        Style.RESET_ALL
                    )

                    pause()


        elif choice == "2":

            config[
                "download_folder"
            ] = default_download_folder()

            ensure_folder(
                config[
                    "download_folder"
                ]
            )

            save_config(
                config
            )


        elif choice == "3":

            config[
                "check_updates"
            ] = not config.get(
                "check_updates",
                True
            )

            save_config(
                config
            )


        elif choice == "4":

            return


# ---------- Main Menu ----------

def menu(config):

    while True:

        clear()

        print(
            Fore.WHITE +
            BANNER +
            Style.RESET_ALL
        )

        print(
            "\nSave location:"
        )

        print(
            config[
                "download_folder"
            ]
        )

        print(
            "\n1. Download media"
        )

        print(
            "2. Settings"
        )

        print(
            "3. Exit"
        )

        choice = input(
            "\nChoice: "
        ).strip()


        if choice == "1":

            while True:

                download_video(
                    config
                )

                again = input(
                    "\nDownload another? (y/n): "
                ).lower()

                if again != "y":
                    break


        elif choice == "2":

            settings(
                config
            )


        elif choice == "3":

            clear()

            print(
                "Goodbye."
            )

            break


# ---------- Launch ----------

def main():

    config = load_config()

    config = first_setup(
        config
    )

    if not check_dependencies(
        config
    ):

        return

    menu(
        config
    )


if __name__ == "__main__":

    try:

        main()

    except Exception as error:

        print(
            Fore.RED +
            "\nUnexpected error:"
            +
            Style.RESET_ALL
        )

        print(
            error
        )

        input(
            "\nPress Enter to close..."
        )