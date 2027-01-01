import json
import os
import re
import subprocess
from datetime import datetime

def slugify(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

def fetch_playlist(url):
    cmd = ["yt-dlp", "--flat-playlist", "-J", url]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(result.stdout)

def main():
    os.makedirs("archives", exist_ok=True)
    with open("playlists.json", "r", encoding="utf-8") as f:
        playlists = json.load(f)

    summary_lines = [f"# YouTube & YouTube Music Archive\n\n*Last Update : {datetime.now().strftime('%d/%m/%Y à %H:%M')}*\n"]

    for pl in playlists:
        name = pl["name"]
        url = pl["url"]
        filename = f"archives/{slugify(name)}.md"
        print(f"Extracting : {name}...")

        try:
            data = fetch_playlist(url)
            entries = data.get("entries", [])
            
            lines = [f"# {name}\n", f"🔗 [See original playlist]({url}) — **{len(entries)} titres**\n\n"]
            lines.append("| # | Title | Artist | Link |\n| :---: | :--- | :--- | :---: |\n")

            for idx, entry in enumerate(entries, 1):
                title = (entry.get("title") or "Unknown title").replace("|", "-")
                uploader = (entry.get("uploader") or entry.get("channel") or "Unknown").replace("|", "-")
                video_id = entry.get("id", "")
                video_url = f"https://youtube.com{video_id}" if video_id else ""
                lines.append(f"| {idx} | {title} | {uploader} | [▶️]({video_url}) |\n")

            with open(filename, "w", encoding="utf-8") as out:
                out.writelines(lines)

            summary_lines.append(f"- **[{name}]({filename})** ({len(entries)} titres)")

        except Exception as e:
            print(f"Erreur sur {name} : {e}")
            summary_lines.append(f"- **{name}** : ⚠️ Error while fetching")

    with open("README.md", "w", encoding="utf-8") as readme:
        readme.write("\n".join(summary_lines) + "\n")

if __name__ == "__main__":
    main()
