import yt_dlp
import whisper
from deep_translator import GoogleTranslator
from gtts import gTTS
import time
import subprocess
import sys


def check_ffmpeg():
    """Verify FFmpeg is installed."""
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    except FileNotFoundError:
        print("Error: FFmpeg is not installed. Please install it first.")
        sys.exit(1)


def download_audio(youtube_url, output_file="audio.mp3"):
    """Download audio from a YouTube video."""
    try:
        options = {
            "format": "bestaudio/best",
            "outtmpl": output_file.replace(".mp3", ".%(ext)s"),
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        }
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([youtube_url])
        print(f"Audio downloaded as {output_file}")
    except Exception as e:
        print(f"Download failed: {e}")
        return None


def transcribe_audio(audio_file, model_type="base"):
    """Transcribe audio using Whisper."""
    try:
        model = whisper.load_model(model_type)
        result = model.transcribe(audio_file)
        return result["text"]
    except Exception as e:
        print(f"Transcription failed: {e}")
        return None


def split_text(text, max_length=5000):
    """Split text into chunks for processing."""
    return [text[i:i + max_length] for i in range(0, len(text), max_length)]


def translate_text(text, target_language="es", retries=3):
    """Translate text with retry logic."""
    parts = split_text(text)
    translated = []
    for part in parts:
        for attempt in range(retries):
            try:
                translated.append(GoogleTranslator(source="auto", target=target_language).translate(part))
                break
            except Exception as e:
                if attempt == retries - 1:
                    print(f"Translation failed: {e}")
                    translated.append("[TRANSLATION_ERROR]")
                time.sleep(2)
    return " ".join(translated)


def text_to_speech(text, output_file="output.mp3", lang="en"):
    """Convert text to speech using gTTS."""
    try:
        tts = gTTS(text=text, lang=lang)
        tts.save(output_file)
        print(f"Audio saved as {output_file}")
    except Exception as e:
        print(f"Audio generation failed: {e}")


def get_language_code():
    """Prompt user to select a target language."""
    languages = {
        "1": ("Bengali", "bn"),
        "2": ("Japanese", "ja"),
        "3": ("Spanish", "es"),
        # Add other languages as needed
    }
    print("Select a language:")
    for num, (name, _) in languages.items():
        print(f"{num}: {name}")
    choice = input("Enter your choice: ")
    return languages.get(choice, ("English", "en"))[1]


def main():
    check_ffmpeg()
    youtube_url = input("Enter YouTube URL: ")
    audio_file = "downloaded_audio.mp3"
    
    print("\nDownloading audio...")
    download_audio(youtube_url, audio_file)
    
    print("\nTranscribing audio...")
    transcription = transcribe_audio(audio_file)
    if not transcription:
        sys.exit(1)
    
    lang = get_language_code()
    print("\nTranslating text...")
    translation = translate_text(transcription, lang)
    
    print("\nGenerating speech...")
    text_to_speech(translation, "final_audio.mp3", lang)
    print("\nProcess completed!")


if __name__ == "__main__":
    main()