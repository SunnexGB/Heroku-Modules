# Copyright (c) 2026 Dinger_JC
# 🔒 Licensed under the MIT
# 🌐 https://opensource.org/license/mit

# requires: curl-cffi beautifulsoup4
# meta banner: https://github.com/SunnexGB/Heroku-Modules/blob/main/Assets/dcdl/dcdl.png?raw=true
# meta pic: https://github.com/SunnexGB/Heroku-Modules/blob/main/Assets/dcdl/dcdl.png?raw=true
# meta fhsdesc: Downloader, Porn, Загрузчик, порно, 18+
# meta developer: @H_SunMods
# scope: heroku_min 2.2.0

# current version
__version__ = (1, 0, 0)

import asyncio
import functools
import json
import logging
import math
import os
import re
import shutil
import time
from datetime import timedelta
from fractions import Fraction
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from curl_cffi.requests import AsyncSession
from .. import loader, utils


logger = logging.getLogger(__name__)


class Markup(str):
    pass


def action(name, view=None):
    def decorator(function):
        @functools.wraps(function)
        async def wrapper(self, call):
            toast = await function(self, call)
            if view:
                await self.show(view, self.render(view))
            return toast
        wrapper.action_name = name
        return wrapper
    return decorator


@loader.tds
class dcdl(loader.Module):
    """Adult video downloader..."""
    strings = {
        "name": "dcdl",
        "preview_win": """<blockquote><img src="{url}"/></blockquote>""",
        "form_placeholder": "🪐",
        "progress_blank": "ㅤ",
        "progress_percent": "{percent}%",
        "input_link": "Send the video link",
        "input_folder": "Send the download folder path",
        "empty_value": "-",
        "unknown": "Unknown",
        "yes_value": "Yes",
        "no_value": "No",
        "speed_value": "{value} MB/s",
        "size_megabytes": "{value} MB",
        "size_gigabytes": "{value} GB",
        "size_progress": "{done} / {total}",
        "state_idle": "Download status will be displayed here",
        "state_checking": "Checking...",
        "state_connection": "Connection...",
        "state_info": "Getting info...",
        "state_ready": "Video is ready!",
        "state_downloading": "Downloading video...",
        "state_sending": "Sending...",
        "state_sent": "Done <3",
        "state_saved": "Video downloaded: {path}",
        "state_aborted": "Download aborted",
        "state_error": "Error: {error}",
        "toast_no_link": "Insert a link first",
        "toast_busy": "A task is already running",
        "toast_nothing_to_stop": "Nothing to stop",
        "toast_history_cleared": "History cleared",
        "cfg_download_folder": "Download folder",
        "error_unsupported": "Downloads are only available from {sites}",
        "error_extract": "Video extraction error",
        "log_probe_failed": "Video info probe failed",
        "log_failed": "Download failed",
        "version_name": "Version: {version}",
        "cfg_keep_on_disk": "Keep downloaded files on disk after sending to chat",
        "cfg_save_history": "Save links of checked videos to the history",
        "header": """<tg-button-row align="right"><tg-button type="callback_data" data="dcdl_{close_action}"><tg-emoji emoji-id=5778527486270770928>❌</tg-emoji></tg-button></tg-button-row>
<aside><b>{title}</b><cite>{version_name}</cite></aside>""",
        "controls_idle": """<tg-button-row align="center"><tg-button type="callback_data" data="dcdl_download">Download</tg-button><tg-button type="callback_data" data="dcdl_stop"><tg-emoji emoji-id=6028103526125672747>⬜️</tg-emoji></tg-button><tg-button type="callback_data" data="dcdl_settings"><tg-emoji emoji-id=5870982283724328568>⚙️</tg-emoji></tg-button></tg-button-row>""",
        "controls_busy": """<tg-button-row align="center"><tg-button type="callback_data" data="dcdl_stop"><tg-emoji emoji-id=6028103526125672747>⬜️</tg-emoji></tg-button><tg-button type="callback_data" data="dcdl_settings"><tg-emoji emoji-id=5870982283724328568>⚙️</tg-emoji></tg-button></tg-button-row>""",
        "main": """{header}
{preview_win}
<tg-button-row><tg-button type="switch_inline_query_current_chat" query="{link_query}"><tg-emoji emoji-id=6021344879689341042>⛓️</tg-emoji>Insert link to video</tg-button></tg-button-row>
<table><tr><td align="center" valign="middle"><tg-emoji emoji-id=5872771279337033184>⬇️</tg-emoji></td><td><b>{headline}</b><br>{status}</td></tr></table>
<tg-button-row><tg-button type="copy_text" text="{progress_percent}">{progress_percent}</tg-button></tg-button-row>
<p></p>
<table bordered compact><tr><th align="center" valign="middle">Speed<br>{speed}</th><th align="center" valign="middle">Max speed<br>{max_speed}</th><th align="center" valign="middle">Size<br>{size}</th></tr><tr><th align="center" valign="middle">Quality<br>{quality}</th><th align="center" valign="middle">FPS<br>{fps}</th><th align="center" valign="middle">Duration<br>{duration}</th></tr></table>
<p></p>
{controls}""",
        "confirm": """{header}
<aside><b>Download confirmation</b></aside>
<p>The file size is about <b>{size}</b>.<br>Videos can be very large and may fill up your disk.<br>Do you want to download it?</p>
<tg-button-row align="center"><tg-button type="callback_data" data="dcdl_confirm" style="success">Yes, download</tg-button><tg-button type="callback_data" data="dcdl_cancel" style="danger">Cancel</tg-button></tg-button-row>""",
        "fragments": """{header}
<aside><b>Download stopped</b></aside>
<p>Delete the downloaded fragments of the video?</p>
<tg-button-row align="center"><tg-button type="callback_data" data="dcdl_delete" style="danger">Yes, delete</tg-button><tg-button type="callback_data" data="dcdl_keep">No, keep</tg-button></tg-button-row>""",
        "settings": """{header}
<aside><b>Settings</b></aside>
<table bordered><tr><th valign="middle"><tg-emoji emoji-id=5776213190387961618>🕓</tg-emoji>History</th><th align="right" valign="middle"><tg-button type="callback_data" data="dcdl_toggle_history">{history_state}</tg-button></th></tr><tr><th valign="middle"><tg-emoji emoji-id=5870570722778156940>📁</tg-emoji>The path of saved videos</th><th align="right" valign="middle"><tg-button type="switch_inline_query_current_chat" query="{folder_query}">{folder}</tg-button></th></tr><tr><th valign="middle"><tg-emoji emoji-id=5870982283724328568>⚙️</tg-emoji>Keep on disk</th><th align="right" valign="middle"><tg-button type="callback_data" data="dcdl_toggle_keep">{keep}</tg-button></th></tr></table>
<p></p>
<tg-button-row><tg-button type="callback_data" data="dcdl_info"><tg-emoji emoji-id=5258503720928288433>ℹ️</tg-emoji></tg-button><tg-button type="callback_data" data="dcdl_history"><tg-emoji emoji-id=6021620268697393273>ℹ️</tg-emoji></tg-button><tg-button type="callback_data" data="dcdl_clear"><tg-emoji emoji-id=6021413766669801212>🗑</tg-emoji></tg-button></tg-button-row>
<p></p>
<aside><b>Social</b></aside>
<p></p>
<tg-button-row><tg-button type="url" url="https://www.tiktok.com/@dinger_jc"><tg-emoji emoji-id=5280662183057825163>🎥</tg-emoji></tg-button><tg-button type="url" url="https://t.me/Jitus_Circus"><tg-emoji emoji-id=5296432770392791386>✈️</tg-emoji></tg-button><tg-button type="url" url="https://github.com/Dinger-JC/Deubaso-Composifity"><tg-emoji emoji-id=4961044117187462239>🐙</tg-emoji></tg-button></tg-button-row>""",
        "info": """{header}
<aside><b>Info</b></aside>
<aside>Deubaso Composifity is Copyright © 2026 by Dinger_JC, All rights reserved<br><br>This is a modern app for downloading videos from 18+ websites. It downloads videos and previews in the best quality.<br><br>You have the right to use and make unlimited copies of this application. The author does not provide or imply any guarantees. The author is not responsible for data loss, damages, loss of profits, or any other type of loss resulting from the use or inability to use this application.<br><br>Any suggestions, requests, or comments are welcome!</aside>""",
        "history": """{header}
<aside><b>History</b></aside>
<blockquote><table bordered><tr><td>Date</td><td>Link</td></tr></table>
{years}</blockquote>""",
        "history_empty": "History is empty",
        "history_year": "<details><summary>🌎 <b>{year}</b></summary>{months}</details>",
        "history_month": "<details><summary>🗓 <b>{month}</b></summary>{days}</details>",
        "history_day": "<details><summary>📌 <b>{day}</b></summary><table bordered compact>{rows}</table></details>",
        "history_row": """<tr><td align="center" valign="middle"><tg-emoji emoji-id=5776213190387961618>🕓</tg-emoji> {clock}</td><td align="center" valign="middle"><tg-button type="url" url="{link}">Link</tg-button></td></tr>""",
        "history_on": "Show<tg-emoji emoji-id=5341624059799034827>👩‍💻</tg-emoji>",
        "history_off": "Hide",
    }

    def __init__(self):
        self.default_folder = "/tmp"
        self.config = loader.ModuleConfig(
            loader.ConfigValue(
                "download_folder",
                self.default_folder,
                lambda: self.strings("cfg_download_folder"),
                validator=loader.validators.String(min_len=1),
            ),
            loader.ConfigValue(
                "keep_on_disk",
                False,
                lambda: self.strings("cfg_keep_on_disk"),
                validator=loader.validators.Boolean(),
            ),
            loader.ConfigValue(
                "save_history",
                True,
                lambda: self.strings("cfg_save_history"),
                validator=loader.validators.Boolean(),
            ),
        )
        self.translate_format = lambda key, **values: Markup(
            self.strings(key).format(
                **{
                    name: value if isinstance(value, Markup) else utils.escape_html(str(value))
                    for name, value in values.items()
                }
            )
        )
        self.application_title = "Deubaso Composifity"
        self.application_version = "2026.12.10.3" # 2026.10.19.2 => 2026.12.10.3
        self.placeholder_preview = "https://raw.githubusercontent.com/Dinger-JC/Deubaso-Composifity/main/main/images/png/preview.png"
        self.patterns = {
            "link": r"https?://\S+",
            "filename": r'[\\/:*?"<>|\s]+',
            "best_preview": r"_m(\.mp4\.jpg)$",
            "pornobomba_video": r'https?://[^\s"\'<>]+?/get_file/\d+/[0-9a-f]+/\d+/\d+/\d+\.mp4/?',
        }
        self.queries = {"link": "dclink", "folder": "dcfolder"}
        self.progress_steps = 10
        self.settle_delay = 0.3
        self.form_lifetime = 24 * 60 * 60
        self.hidden_name = "\u00ad"
        self.impersonation = "chrome131"
        self.request_timeout = 30
        self.probe_timeout = 20
        self.update_interval = 2
        self.history_limit = 100
        self.chunk_size = 256 * 1024
        self.megabyte = 1024 * 1024
        self.gigabyte = 1024 * 1024 * 1024
        self.quality_tags = ("4k", "2k", "1080p", "720p", "640p", "480p", "360p", "240p", "144p")
        self.base_headers = {
            "sec-ch-ua": '"Not_A Brand";v="8", "Chromium";v="131", "Google Chrome";v="131"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "upgrade-insecure-requests": "1",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.6778.109 Safari/537.36",
            "accept": "*/*",
            "sec-fetch-site": "cross-site",
            "sec-fetch-mode": "cors",
            "sec-fetch-user": "?1",
            "sec-fetch-dest": "video",
            "accept-language": "ru,en-US;q=0.9,en;q=0.8",
            "range": "bytes=0-",
        }
        self.sites = {
            "strip2": {
                "name": "Strip2",
                "domain": "vps402.strip2.co",
                "preview": r"https://ru-xts\.spac\.me/tfil/[^\"']+\.jpg", # inf => ru
                "title": r"\s*[-–—]\s*Strip2\.co\s*$",
            },
            "analmedia": {
                "name": "AnalMedia",
                "domain": "anal.media",
                "preview": r"https://anal\\.media/uploads/img/[^\"']+\\.jpg", # wp-content => img  \ я ебал просто фулл копипаст с коммита будет
                "title": r"\s*[-–—]\s*AnalMedia\s*$",
            },
            "rule34video": {
                "name": "Rule34Video",
                "domain": "rule34video.com",
                "preview": r"https://rule34video\.com/contents/videos_screenshots/\d+/\d+/preview_{tag}\.mp4\.jpg",
                "title": r"(?!)",
            },
            "xgroovy": {
                "name": "XGroovy",
                "domain": "rt.xgroovy.com",
                "preview": r"https://i\.xgroovy\.com/contents/videos_screenshots/[^\"']+\.jpg",
                "title": r"(?!)",
            },
            "pornobomba": {
                "name": "PornoBomba",
                "domain": "porno-bomba.net",
                "preview": r"https://img\.pbembed\.me/contents/videos_screenshots/\d+/\d+/preview_m\.mp4\.jpg",
                "title": r"\s*порно видео онлайн смотреть бесплатно\s*$",
            },
        }
        self.domains = {info["domain"]: name for name, info in self.sites.items()}
        self.site_names = ", ".join(info["name"] for info in self.sites.values())
        self.busy_states = ("checking", "downloading", "uploading")
        self.win = self.new_win()
        self.actions = {}
        for name in dir(type(self)):
            function = getattr(type(self), name)
            if hasattr(function, "action_name"):
                self.actions[f"dcdl_{function.action_name}"] = getattr(self, name)

    async def client_ready(self, client, db):
        if not self.config["download_folder"]:
            self.config["download_folder"] = self.default_folder

    async def on_unload(self):
        await self.release_form()

    @loader.command()
    async def dcdl(self, message):
        """Open dl-panel"""
        await self.release_form()
        self.win = self.new_win()
        win = self.win
        win["chat_id"] = utils.get_chat_id(message)
        self.set_status("state_idle")
        win["form"] = await self.inline.form(
            "",
            message,
            reply_markup=[
                [
                    {
                        "text": self.hidden_name,
                        "input": self.strings("input_link"),
                        "handler": self.insert_link,
                        "_switch_query": self.queries["link"],
                    },
                    {
                        "text": self.hidden_name,
                        "input": self.strings("input_folder"),
                        "handler": self.set_folder,
                        "_switch_query": self.queries["folder"],
                    },
                ]
            ],
            rich_message=self.strings("form_placeholder"),
            ttl=self.form_lifetime,
            silent=True,
        )
        await asyncio.sleep(self.settle_delay)
        await self.show("main", self.main_window())
        link = self.find_link(utils.get_args_raw(message))
        if link:
            self.apply_link(link)
            await self.begin_load()

    @loader.callback_handler()
    async def dcdl_callback_handler(self, call):
        handler = self.actions.get(call.data)
        if handler is not None:
            await call.answer(await handler(call))

    async def release_form(self):
        self.cancel_dl()
        form = self.win["form"]
        if form:
            await form.unload()

    def join(self, items):
        return Markup("".join(items))

    def header(self, close_action):
        return self.translate_format(
            "header",
            close_action=close_action,
            title=self.application_title,
            version_name=self.translate_format("version_name", version=self.application_version),
        )

    def new_win(self):
        return {
            "state": "idle",
            "view": "main",
            "form": None,
            "chat_id": None,
            "task": None,
            "status": None,
            "link": None,
            "title": self.site_names,
            "video_url": None,
            "preview_url": self.placeholder_preview,
            "headers": None,
            "size_bytes": None,
            "quality": None,
            "fps": None,
            "duration": None,
            "downloaded": 0,
            "speed": None,
            "max_speed": None,
            "partial_path": "",
            "final_path": "",
        }

    def apply_link(self, link):
        kept = {key: self.win[key] for key in ("form", "chat_id")}
        self.win = self.new_win()
        self.win.update(kept, link=link)
        self.set_status("state_idle")

    def find_link(self, content):
        match = re.search(self.patterns["link"], content)
        return match.group(0) if match else None

    def detect_site(self, link):
        return self.domains.get(urlparse(link).netloc)

    def set_status(self, key, **values):
        self.win["status"] = self.translate_format(key, **values)

    def cancel_dl(self):
        task = self.win["task"]
        if task:
            task.cancel()

    def delete_files(self, *paths):
        for path in paths:
            if os.path.exists(path):
                os.remove(path)

    def display_size(self, size_bytes):
        if size_bytes is None:
            return self.strings("empty_value")
        if size_bytes == 0:
            return self.strings("unknown")
        if size_bytes >= self.gigabyte:
            return self.translate_format("size_gigabytes", value=f"{size_bytes / self.gigabyte:.2f}")
        return self.translate_format("size_megabytes", value=f"{size_bytes / self.megabyte:.1f}")

    def display_speed(self, speed):
        if speed is None:
            return self.strings("empty_value")
        return self.translate_format("speed_value", value=f"{speed:.2f}")

    def display_info(self, value):
        if value is None:
            return self.strings("empty_value")
        return value

    def display_progress(self):
        win = self.win
        if win["size_bytes"]:
            return f"{win['downloaded'] * 100 / win['size_bytes']:.0f}%"
        return self.display_size(win["downloaded"])

    def display_percent(self):
        win = self.win
        if win["state"] not in ("downloading", "uploading"):
            return self.strings("progress_blank")
        if not win["size_bytes"]:
            return self.strings("progress_blank")
        percent = min(100, win["downloaded"] * 100 // win["size_bytes"])
        step = 100 // self.progress_steps
        return self.translate_format("progress_percent", percent=percent // step * step)

    def generate_headers(self, domain):
        return {**self.base_headers, "referer": f"https://{domain}/"}

    def render(self, view):
        return getattr(self, f"{view}_window")()

    def main_window(self):
        win = self.win
        size = self.display_size(win["size_bytes"])
        if win["state"] == "downloading":
            size = self.translate_format(
                "size_progress",
                done=self.display_size(win["downloaded"]),
                total=size,
            )
        return self.translate_format(
            "main",
            header=self.header("close"),
            preview_win=self.translate_format("preview_win", url=win["preview_url"]),
            link_query=f"{self.queries['link']} ",
            headline=win["title"],
            status=win["status"],
            progress_percent=self.display_percent(),
            speed=self.display_speed(win["speed"]),
            max_speed=self.display_speed(win["max_speed"]),
            size=size,
            quality=self.display_info(win["quality"]),
            fps=self.display_info(win["fps"]),
            duration=self.display_info(win["duration"]),
            controls=self.translate_format(
                "controls_busy" if win["state"] in self.busy_states else "controls_idle"
            ),
        )

    def confirm_window(self):
        return self.translate_format(
            "confirm",
            header=self.header("cancel"),
            size=self.display_size(self.win["size_bytes"]),
        )

    def fragments_window(self):
        return self.translate_format("fragments", header=self.header("keep"))

    def info_window(self):
        return self.translate_format("info", header=self.header("settings"))

    def settings_window(self):
        options = self.lookup("dcdl").config
        return self.translate_format(
            "settings",
            header=self.header("main"),
            history_state=self.translate_format("history_on" if options["save_history"] else "history_off"),
            folder=options["download_folder"],
            folder_query=f"{self.queries['folder']} ",
            keep=self.strings("yes_value" if options["keep_on_disk"] else "no_value"),
        )

    def history_window(self):
        groups = {}
        for entry in reversed(self.get("history", [])):
            moment = time.localtime(entry["timestamp"])
            year = time.strftime("%Y", moment)
            month = time.strftime("%B", moment)
            day = time.strftime("%Y.%m.%d", moment)
            clock = time.strftime("%H:%M:%S", moment)
            groups.setdefault(year, {}).setdefault(month, {}).setdefault(day, []).append(
                (clock, entry["link"])
            )
        years = [self.translate_format("history_empty")]
        if groups:
            years = []
        for year, months in groups.items():
            month_blocks = []
            for month, days in months.items():
                day_blocks = []
                for day, entries in days.items():
                    rows = self.join(
                        self.translate_format("history_row", clock=clock, link=link)
                        for clock, link in entries
                    )
                    day_blocks.append(self.translate_format("history_day", day=day, rows=rows))
                month_blocks.append(
                    self.translate_format("history_month", month=month, days=self.join(day_blocks))
                )
            years.append(self.translate_format("history_year", year=year, months=self.join(month_blocks)))
        return self.translate_format("history", header=self.header("settings"), years=self.join(years))

    async def show(self, view, page):
        self.win["view"] = view
        await self.win["form"].edit(rich_message=page)

    async def refresh_main(self):
        if self.win["view"] == "main":
            await self.show("main", self.main_window())

    async def fail(self, error):
        logger.exception(self.strings("log_failed"), exc_info=error)
        self.delete_files(self.win["partial_path"])
        self.win.update(state="error", speed=None)
        self.set_status("state_error", error=error)
        await self.refresh_main()

    def write_history(self, link):
        entry = {"timestamp": int(time.time()), "link": link}
        self.set("history", (self.get("history", []) + [entry])[-self.history_limit:])

    async def insert_link(self, call, value):
        link = self.find_link(value)
        if link and self.win["state"] not in self.busy_states:
            self.apply_link(link)
            await self.begin_load()

    async def set_folder(self, call, value):
        self.lookup("dcdl").config["download_folder"] = value.strip()
        await self.show("settings", self.settings_window())

    @action("close")
    async def close_window(self, call):
        form = self.win["form"]
        await self.release_form()
        self.win = self.new_win()
        await form.delete()

    @action("main", view="main")
    async def open_main(self, call):
        return None

    @action("settings", view="settings")
    async def open_settings(self, call):
        return None

    @action("info", view="info")
    async def open_info(self, call):
        return None

    @action("history", view="history")
    async def open_history(self, call):
        return None

    @action("clear", view="settings")
    async def clear_history(self, call):
        self.set("history", [])
        return self.strings("toast_history_cleared")

    @action("toggle_keep", view="settings")
    async def toggle_keep(self, call):
        options = self.lookup("dcdl").config
        options["keep_on_disk"] = not options["keep_on_disk"]

    @action("toggle_history", view="settings")
    async def toggle_history(self, call):
        options = self.lookup("dcdl").config
        options["save_history"] = not options["save_history"]

    async def begin_load(self):
        win = self.win
        win["state"] = "checking"
        self.set_status("state_checking")
        await self.show("main", self.main_window())
        win["task"] = asyncio.ensure_future(self.load_media())

    @action("download")
    async def start_download(self, call):
        win = self.win
        if not win["link"]:
            return self.strings("toast_no_link")
        if win["state"] in self.busy_states:
            return self.strings("toast_busy")
        if not win["video_url"]:
            await self.begin_load()
            return None
        win["state"] = "confirm"
        await self.show("confirm", self.confirm_window())

    @action("cancel", view="main")
    async def decline_download(self, call):
        self.win["state"] = "ready"

    @action("confirm", view="main")
    async def confirm_download(self, call):
        win = self.win
        if win["state"] != "confirm":
            return None
        win.update(state="downloading", downloaded=0, speed=None, max_speed=None)
        self.set_status("state_downloading", progress=self.display_progress())
        win["task"] = asyncio.ensure_future(self.run_download())

    @action("stop")
    async def stop_download(self, call):
        win = self.win
        state = win["state"]
        if state not in ("checking", "downloading"):
            return self.strings("toast_nothing_to_stop")
        self.cancel_dl()
        if state == "downloading":
            win["state"] = "stopped"
            await self.show("fragments", self.fragments_window())
            return None
        win["state"] = "idle"
        self.set_status("state_aborted")
        await self.show("main", self.main_window())

    @action("delete", view="main")
    async def delete_fragments(self, call):
        self.delete_files(self.win["partial_path"])
        self.win.update(state="ready", speed=None, max_speed=None)
        self.set_status("state_aborted")

    @action("keep", view="main")
    async def keep_fragments(self, call):
        self.win.update(state="ready", speed=None, max_speed=None)
        self.set_status("state_aborted")

    def find_video(self, site, soup, page_source):
        if site == "strip2":
            sources = [node.get("href") for node in soup.select('a[href*="vps402.strip2.co.mp4"]')]
            return next((item for item in sources if f"/x{len(sources) - 1}/" in item), sources[-1])
        if site == "analmedia":
            return soup.select_one("video source").get("src")
        if site == "rule34video":
            sources = soup.select("a.tag_item")
            return next(
                (
                    node.get("href")
                    for tag in self.quality_tags
                    for node in sources
                    if tag in "".join(node.strings).lower()
                ),
                None,
            )
        if site == "xgroovy":
            sources = soup.select("source")
            return next(
                (
                    node.get("src")
                    for tag in self.quality_tags
                    for node in sources
                    if node.get("title") == tag
                ),
                None,
            )
        return re.findall(self.patterns["pornobomba_video"], page_source)[0]

    def find_preview(self, site, page_source):
        pattern = self.sites[site]["preview"]
        for tag in self.quality_tags:
            match = re.search(pattern.replace("{tag}", re.escape(tag)), page_source)
            if match:
                return re.sub(self.patterns["best_preview"], r"\1", match.group(0))
        return self.placeholder_preview

    async def probe_size(self, http, video_url, headers):
        response = await http.get(video_url, headers=headers, stream=True, timeout=self.request_timeout)
        try:
            response.raise_for_status()
            return int(response.headers.get("Content-Length", 0))
        finally:
            await response.aclose()

    async def probe_info(self, video_url, headers):
        ffprobe = shutil.which("ffprobe")
        if ffprobe is None:
            return {}
        try:
            process = await asyncio.create_subprocess_exec(
                ffprobe,
                "-v", "error",
                "-headers", "".join(f"{key}: {value}\r\n" for key, value in headers.items()),
                "-show_streams",
                "-of", "json",
                video_url,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
            )
            output, _ = await asyncio.wait_for(process.communicate(), self.probe_timeout)
            streams = json.loads(output)["streams"]
            video = next(stream for stream in streams if stream["codec_type"] == "video")
            return {
                "quality": f"{video['width']}x{video['height']}",
                "fps": str(math.ceil(float(Fraction(video["avg_frame_rate"])))),
                "duration": str(timedelta(seconds=float(video["duration"]))).split(".")[0],
            }
        except Exception:
            logger.warning(self.strings("log_probe_failed"), exc_info=True)
            return {}

    async def load_media(self):
        win = self.win
        try:
            link = win["link"]
            if self.lookup("dcdl").config["save_history"]:
                self.write_history(link)
            site = self.detect_site(link)
            if site is None:
                raise ValueError(self.strings("error_unsupported").format(sites=self.site_names))
            headers = self.generate_headers(urlparse(link).netloc)
            self.set_status("state_connection")
            await self.refresh_main()
            async with AsyncSession(impersonate=self.impersonation) as http:
                page = await http.get(link, timeout=self.request_timeout)
                page.raise_for_status()
                page_source = page.content.decode("utf-8", errors="ignore")
                soup = BeautifulSoup(page_source, "html.parser")
                video_url = self.find_video(site, soup, page_source)
                if video_url is None:
                    raise ValueError(self.strings("error_extract"))
                title = "".join(soup.find("title").strings).strip()
                win.update(
                    title=re.sub(self.sites[site]["title"], "", title, flags=re.IGNORECASE).strip(),
                    video_url=video_url,
                    headers=headers,
                    preview_url=self.find_preview(site, page_source),
                )
                self.set_status("state_info")
                await self.refresh_main()
                win["size_bytes"] = await self.probe_size(http, video_url, headers)
            win.update(await self.probe_info(video_url, headers))
            win["state"] = "ready"
            self.set_status("state_ready")
            await self.refresh_main()
        except Exception as error:
            await self.fail(error)

    async def run_download(self):
        win = self.win
        try:
            options = self.lookup("dcdl").config
            os.makedirs(options["download_folder"], exist_ok=True)
            file_name = re.sub(self.patterns["filename"], " ", win["title"]).strip()
            win["final_path"] = os.path.join(options["download_folder"], f"{file_name}.mp4")
            win["partial_path"] = f"{win['final_path']}.part"
            window_started = time.monotonic()
            window_bytes = 0
            async with AsyncSession(impersonate=self.impersonation) as http:
                response = await http.get(
                    win["video_url"],
                    headers=win["headers"],
                    stream=True,
                    timeout=self.request_timeout,
                )
                try:
                    response.raise_for_status()
                    with open(win["partial_path"], "wb") as file:
                        async for chunk in response.aiter_content(chunk_size=self.chunk_size):
                            file.write(chunk)
                            win["downloaded"] += len(chunk)
                            window_bytes += len(chunk)
                            elapsed = time.monotonic() - window_started
                            if elapsed < self.update_interval:
                                continue
                            speed = window_bytes / elapsed / self.megabyte
                            win.update(speed=speed, max_speed=max(win["max_speed"] or 0, speed))
                            self.set_status("state_downloading", progress=self.display_progress())
                            await self.refresh_main()
                            window_started = time.monotonic()
                            window_bytes = 0
                finally:
                    await response.aclose()
            os.replace(win["partial_path"], win["final_path"])
            win.update(state="uploading", speed=None)
            self.set_status("state_sending")
            await self.refresh_main()
            await self.client.send_file(win["chat_id"], win["final_path"], supports_streaming=True)
            if options["keep_on_disk"]:
                self.set_status("state_saved", path=win["final_path"])
            else:
                self.delete_files(win["final_path"])
                self.set_status("state_sent")
            win["state"] = "ready"
            await self.refresh_main()
        except Exception as error:
            await self.fail(error)