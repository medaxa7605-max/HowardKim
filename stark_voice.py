"""Optional offline Vosk voice companion for STARK SOLUTIONS V5.2.

Install voice-requirements.txt and a Vosk language model separately.
The wake phrase is detected in offline speech recognition, not by a
dedicated low-power neural wake-word chip. Microphone use is visible
and can be stopped with Ctrl+C.
"""
import getpass
import json
import os
import queue
import sys
import time

import httpx

def main():
    try:
        import sounddevice as sd
        from vosk import Model, KaldiRecognizer
        import pyttsx3
    except ImportError as exc:
        raise SystemExit("Install optional packages: pip install -r voice-requirements.txt") from exc

    server=os.getenv("STARK_SERVER_URL","").rstrip("/")
    model_path=os.getenv("STARK_VOSK_MODEL_PATH","")
    if not server.startswith("https://") or not model_path or not os.path.isdir(model_path):
        raise SystemExit("Set STARK_SERVER_URL=https://... and STARK_VOSK_MODEL_PATH to a downloaded Vosk model folder.")
    subject=input("STARK account ID: ").strip()
    bootstrap=getpass.getpass("Session bootstrap key: ")
    with httpx.Client(timeout=30) as client:
        response=client.post(server+"/api/v51/session",json={"subject":subject,"bootstrap_key":bootstrap})
        response.raise_for_status()
        token=response.json()["access_token"]
    del bootstrap

    engine=pyttsx3.init()
    engine.setProperty("rate",180)
    def speak(text):
        print("STARK:",text)
        engine.say(text)
        engine.runAndWait()

    model=Model(model_path)
    recognizer=KaldiRecognizer(model,16000)
    audio_queue=queue.Queue()
    def callback(indata,frames,time_info,status):
        if status:
            print("Audio:",status,file=sys.stderr)
        audio_queue.put(bytes(indata))

    speak("JARVIS voice companion is ready. Say Jarvis followed by your request. Press Ctrl+C to stop.")
    headers={"Authorization":"Bearer "+token}
    try:
        with sd.RawInputStream(samplerate=16000,blocksize=8000,dtype="int16",channels=1,callback=callback):
            while True:
                data=audio_queue.get()
                if recognizer.AcceptWaveform(data):
                    text=json.loads(recognizer.Result()).get("text","").strip()
                    if not text:
                        continue
                    print("Heard:",text)
                    lowered=text.lower()
                    if "jarvis" not in lowered and "자비스" not in text:
                        continue
                    task=text.replace("jarvis","").replace("Jarvis","").replace("자비스","").strip(" ,.!?")
                    if not task:
                        speak("네. 무엇을 도와드릴까요?")
                        continue
                    try:
                        with httpx.Client(timeout=180,headers=headers) as client:
                            result=client.post(server+"/api/v52/orchestrate",json={
                                "task":task,"agents":["FRIDAY","TADASHI"],"provider":"auto","use_memory":True})
                            result.raise_for_status()
                            data=result.json()
                        answer=data["synthesis"]["answer"]
                        speak(answer[:1200])
                    except Exception as exc:
                        speak("요청을 처리하지 못했습니다. "+type(exc).__name__)
    except KeyboardInterrupt:
        print("\nSTARK voice companion stopped.")

if __name__=="__main__":
    main()
