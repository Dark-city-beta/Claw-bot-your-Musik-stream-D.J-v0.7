import sys
import json
import os
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path

# Paths
SKILL_DIR = Path(__file__).parent
PLAYLIST_FILE = SKILL_DIR / "current_playlist.json"
FAVORITES_FILE = SKILL_DIR / "favorites.json"

def read_json(filepath, default=None):
    if not filepath.exists():
        return default if default is not None else {}
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default if default is not None else {}

def write_json(filepath, data):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def search_radio_browser(query, search_type="tag"):
    # Bypass OS-level proxies (like dead Outline VPN)
    proxy_support = urllib.request.ProxyHandler({})
    opener = urllib.request.build_opener(proxy_support)
    urllib.request.install_opener(opener)

    # Discover server
    base_url = "http://de1.api.radio-browser.info"
    try:
        req = urllib.request.Request("http://all.api.radio-browser.info/json/servers", headers={'User-Agent': 'OpenClaw-RadioPlayer/1.0'})
        with urllib.request.urlopen(req, timeout=5) as r:
            servers = json.loads(r.read().decode())
            if servers:
                base_url = f"https://{servers[0]['name']}"
    except Exception:
        pass

    if search_type == "tag":
        params = {"tagList": query, "order": "votes", "reverse": "true", "limit": 50, "hidebroken": "true"}
    else:
        params = {"name": query, "order": "votes", "reverse": "true", "limit": 50, "hidebroken": "true"}
        
    url = f"{base_url}/json/stations/search?{urllib.parse.urlencode(params)}"
        
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'OpenClaw-RadioPlayer/1.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            
        playlist = []
        for st in data:
            if st.get('url_resolved'):
                playlist.append({
                    "name": st.get("name", "Unknown Station").strip(),
                    "url": st.get("url_resolved"),
                    "tags": st.get("tags", "")
                })
        return playlist
    except Exception as e:
        print(json.dumps({"error": f"Ошибка поиска радио: {str(e)}"}))
        sys.exit(1)

def kill_mpv():
    subprocess.run(["pkill", "-9", "-f", "mpv --no-video"], stderr=subprocess.DEVNULL)
    # Also ensuring we unpause if it was stuck
    subprocess.run(["pkill", "-CONT", "mpv"], stderr=subprocess.DEVNULL)

def launch_mpv(url):
    kill_mpv()
    # Launch in background, detaching completely from Python
    cmd = f"nohup mpv --no-video '{url}' >/dev/null 2>&1 &"
    os.system(cmd)

def cmd_play(args):
    query = args.get("query", "")
    search_type = args.get("type", "tag")
    
    if not query:
        return {"text": "Ошибака: не указан поисковый запрос."}
    
    stations = search_radio_browser(query, search_type)
    if not stations:
        return {"text": f"К сожалению, по запросу '{query}' радиостанции не найдены."}
        
    # Save the new playlist
    state = {
        "index": 0,
        "mode": "search", # search or favorites
        "stations": stations
    }
    write_json(PLAYLIST_FILE, state)
    
    # Launch first station
    station = stations[0]
    launch_mpv(station["url"])
    return {"text": f"Включаю радио: {station['name']}"}

def cmd_next(args):
    state = read_json(PLAYLIST_FILE, None)
    if not state or not state.get("stations"):
        return {"text": "Список воспроизведения пуст."}
        
    stations = state["stations"]
    next_index = state.get("index", 0) + 1
    
    if next_index >= len(stations):
        next_index = 0 # Loop back to start
        
    state["index"] = next_index
    write_json(PLAYLIST_FILE, state)
    
    station = stations[next_index]
    launch_mpv(station["url"])
    return {"text": f"Следующая станция: {station['name']}"}

def cmd_stop(args):
    kill_mpv()
    return {"text": "Музыка выключена."}

def cmd_pause(args):
    subprocess.run(["pkill", "-STOP", "mpv"], stderr=subprocess.DEVNULL)
    return {"text": "Музыка на паузе."}

def cmd_resume(args):
    subprocess.run(["pkill", "-CONT", "mpv"], stderr=subprocess.DEVNULL)
    return {"text": "Продолжаю воспроизведение."}

def cmd_volume(args):
    action = args.get("action")
    value = args.get("value")
    
    if action == "up":
        subprocess.run(["amixer", "sset", "Master", "10%+"], stdout=subprocess.DEVNULL)
        return {"text": "Сделала громче."}
    elif action == "down":
        subprocess.run(["amixer", "sset", "Master", "10%-"], stdout=subprocess.DEVNULL)
        return {"text": "Сделала тише."}
    elif action == "set" and value is not None:
        try:
            vol = max(0, min(100, int(value)))
            subprocess.run(["amixer", "sset", "Master", f"{vol}%"], stdout=subprocess.DEVNULL)
            return {"text": f"Установила громкость на {vol}%."}
        except ValueError:
            return {"text": "Неверное значение громкости."}
    
    return {"text": "Неизвестная команда громкости."}

def cmd_favorite_add(args):
    state = read_json(PLAYLIST_FILE, None)
    if not state or not state.get("stations"):
        return {"text": "Сейчас не играет ни одна известная станция."}
        
    current_index = state.get("index", 0)
    if current_index >= len(state["stations"]):
        return {"text": "Ошибка: индекс плейлиста неверен."}
        
    station = state["stations"][current_index]
    
    favorites = read_json(FAVORITES_FILE, [])
    # Check if already exists
    if any(f.get("url") == station["url"] for f in favorites):
        return {"text": f"Станция '{station['name']}' уже есть в избранном."}
        
    favorites.append({
        "name": station["name"],
        "url": station["url"]
    })
    write_json(FAVORITES_FILE, favorites)
    
    return {"text": f"Станция '{station['name']}' добавлена в любимые."}

def cmd_favorite_remove(args):
    state = read_json(PLAYLIST_FILE, None)
    if not state or not state.get("stations"):
        return {"text": "Сейчас не играет ни одна известная станция."}
        
    current_index = state.get("index", 0)
    station = state["stations"][current_index]
    
    favorites = read_json(FAVORITES_FILE, [])
    original_len = len(favorites)
    favorites = [f for f in favorites if f.get("url") != station["url"]]
    
    if len(favorites) < original_len:
        write_json(FAVORITES_FILE, favorites)
        return {"text": f"Станция '{station['name']}' удалена из избранного."}
    else:
        return {"text": f"Станцию '{station['name']}' не удалось найти в избранном."}

def cmd_play_favorites(args):
    target_name = args.get("name", "")
    
    favorites = read_json(FAVORITES_FILE, [])
    if not favorites:
        return {"text": "Ваш список избранных станций пока пуст."}
        
    if target_name:
        # User asked for a specific station
        target_name_lower = target_name.lower()
        matched = [f for f in favorites if target_name_lower in f["name"].lower()]
        
        if not matched:
            return {"text": f"Я не нашла в избранном станцию '{target_name}'."}
            
        # Play the specific matched station
        station = matched[0]
        state = {
            "index": 0,
            "mode": "favorites_single",
            "stations": [station]
        }
        write_json(PLAYLIST_FILE, state)
        launch_mpv(station["url"])
        return {"text": f"Включаю из избранного: {station['name']}"}
        
    else:
        # Load all favorites as playlist
        state = {
            "index": 0,
            "mode": "favorites_list",
            "stations": favorites
        }
        write_json(PLAYLIST_FILE, state)
        station = favorites[0]
        launch_mpv(station["url"])
        return {"text": "Включаю ваши любимые станции."}

def main():
    if len(sys.argv) < 3:
        print(json.dumps({"error": "Missing arguments"}))
        sys.exit(1)
        
    command = sys.argv[1]
    
    try:
        args = json.loads(sys.argv[2])
    except json.JSONDecodeError:
        args = {}

    handlers = {
        "play": cmd_play,
        "next": cmd_next,
        "stop": cmd_stop,
        "pause": cmd_pause,
        "resume": cmd_resume,
        "volume": cmd_volume,
        "favorite_add": cmd_favorite_add,
        "favorite_remove": cmd_favorite_remove,
        "play_favorites": cmd_play_favorites
    }
    
    if command in handlers:
        result = handlers[command](args)
        print(json.dumps(result))
    else:
        print(json.dumps({"error": f"Unknown command: {command}"}))

if __name__ == "__main__":
    main()
