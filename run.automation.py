import os
import requests
from shortGPT.config.api_db import ApiKeyManager, ApiProvider
from shortGPT.config.asset_db import AssetDatabase, AssetType
from shortGPT.engine.facts_short_engine import FactsShortEngine
from shortGPT.audio.edge_voice_module import EdgeTTSVoiceModule, EDGE_TTS_VOICENAME_MAPPING
from shortGPT.config.languages import Language

gemini_key = os.environ.get("GEMINI_API_KEY")
coverr_key = os.environ.get("COVERR_API_KEY")
ApiKeyManager.set_api_key(ApiProvider.GEMINI, gemini_key)

def fetch_coverr_asset(query, media_type="videos"):
    url = f"https://api.coverr.co/{media_type}"
    headers = {"x-api-key": coverr_key}
    params = {"query": query}
    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    data = response.json()
    if data.get("hits"):
        # Coverr returns preview/download URLs in the hit object
        first_hit = data["hits"][0]
        return first_hit.get("urls", {}).get("mp4") or first_hit.get("download_url")
    raise ValueError(f"No {media_type} found for: {query}")

video_url = fetch_coverr_asset("nature", "videos")
music_url = fetch_coverr_asset("calm", "audios") # Note the /audios endpoint

AssetDatabase.add_remote_asset("bg video", AssetType.BACKGROUND_VIDEO, video_url)
AssetDatabase.add_remote_asset("bg music", AssetType.BACKGROUND_MUSIC, music_url)

voice_name = EDGE_TTS_VOICENAME_MAPPING[Language.ENGLISH]['male']
voice_module = EdgeTTSVoiceModule(voice_name)

content_engine = FactsShortEngine(
    voiceModule=voice_module,
    facts_type="Interesting space facts",
    background_video_name="bg video",
    background_music_name="bg music",
    num_images=5,
    language=Language.ENGLISH
)

for step_num, step_logs in content_engine.makeContent():
    print(f"Step {step_num}: {step_logs}")
print(f"Video saved at: {content_engine.get_video_output_path()}")
