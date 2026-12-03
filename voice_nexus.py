"""Eenvoudige spraak-interface voor Nexus (microfoon + TTS)."""
import speech_recognition as sr
import pyttsx3
from nexus import Nexus

def main():
    engine = pyttsx3.init()
    recognizer = sr.Recognizer()
    nexus = Nexus(model="qwen3:1.7b")

    def speak(text: str):
        engine.say(text[:400])
        engine.runAndWait()

    print("Zeg iets (Nederlands)... zeg 'stop' om te eindigen.")
    speak("Hallo, ik ben Nexus. Zeg iets.")

    while True:
        with sr.Microphone() as source:
            print("Luisteren...")
            try:
                audio = recognizer.listen(source, timeout=6, phrase_time_limit=12)
            except sr.WaitTimeoutError:
                continue
        try:
            text = recognizer.recognize_google(audio, language="nl-NL")
            print("Jij zei:", text)
            if text.lower().strip() in ("stop", "exit", "quit", "einde"):
                speak("Tot ziens.")
                break
            antwoord = nexus.generate(text)
            print("Nexus:", antwoord)
            speak(antwoord)
        except Exception as e:
            print("Niet verstaan of fout:", e)

if __name__ == "__main__":
    main()
