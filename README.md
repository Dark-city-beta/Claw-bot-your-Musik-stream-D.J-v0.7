# Claw-bot your Musik stream D.J v 0.7 🎧🤖

Welcome to the **Claw-bot Music Stream D.J. v0.7** plugin! This project significantly upgrades the voice capabilities of your OpenClaw assistant by integrating a robust, restriction-free Internet Radio module (powered by [RadioBrowser API](https://www.radio-browser.info/)) and adding intelligent audio ducking to the voice bridge.

## What's Inside?

1. **`voice_bridge.py`** 
   - A fully functional listener/speaker bridge for OpenClaw. 
   - Uses Vosk for local STT (Speech-to-Text) and Silero for TTS (Text-to-Speech).
   - **NEW in v0.7:** Hardware-level Audio "Ducking". When the assistant hears your wake word (e.g., "Максим"), it pauses the background music player instantly using OS signals (`pkill -STOP / -CONT`), allowing it to clearly hear your commands over loud music!

2. **`skills/radio-player/`**
   - A complete native skill for OpenClaw.
   - Searches tens of thousands of global radio stations by genre or name.
   - Plays limitless music via a lightweight background `mpv` process.
   - Saves your "Favorites" list into a local JSON database.
   - Controls OS-level volume seamlessly via `amixer`.

## Prerequisites

- **OpenClaw** (Running locally)
- **Vosk & Silero** (Ensure Python models are downloaded)
- **mpv** (The command-line audio player: `sudo apt install mpv jq curl`)
- **ALSA** (For volume controls)

## Voice Commands (Russian)

The Voice Bridge uses the following Wake Words to activate:  
`Товарищ`, `Компьютер`, `Система`, `Макс`, `Максим`

Once activated, you can command your DJ:

**Playback & Search**
- *"Макс, включи джаз"* (Search by genre/tag)
- *"Компьютер, включи радио рекорд"* (Search by exact station name)
- *"Смени станцию"* / *"Дальше"* (Skip to the next station in the search results)

**Volume Control**
- *"Сделай громче"* / *"Сделай тише"* (±10%)
- *"Накрути громкость на 90"* / *"Сделай очень тихо"* (Set absolute volume)

**Favorites (Избранное)**
- *"Товарищ, добавь эту станцию в избранное"* (Saves current station to database)
- *"Удали эту станцию из избранного"* (Removes it)
- *"Система, включи любимые станции"* (Plays your favorites as a playlist)
- *"Включи из избранного Рога Сатаны"* (Directly plays a specific saved station)

**Controls**
- *"Стоп"* / *"Выключи музыку"* / *"Хватит"*
- *"Поставь на паузу"* / *"Продолжай играть"*

## Installation

1. Copy the `radio-player` folder into your `~/.openclaw/skills/` directory.
2. Edit `~/.openclaw/openclaw.json` and add `"radio-player": { "enabled": true }` to your `plugins.entries`.
3. Replace your old `voice_bridge.py` with the provided v0.7 script.
4. Restart your OpenClaw agent and the Voice Bridge daemon!

Enjoy your endless, lag-free robot DJ! 🤘

## Tags
#OpenClaw #VoiceAssistant #AI #Python #RadioBrowser #MPV #SmartHome #Automation #Linux
