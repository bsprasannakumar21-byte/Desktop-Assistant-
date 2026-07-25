Desktop-Assistant-

InterID-CITS7768

Project Overview:

 1. Executive Summary

The **Desktop Assistant (JARVIS)** is a Python-based virtual assistant application designed to automate routine desktop tasks and provide a hands-free user interaction experience. Inspired by the fictional AI "J.A.R.V.I.S." from the Marvel Cinematic Universe, this project aims to bridge the gap between human commands and machine execution using speech recognition and text-to-speech synthesis. The system is capable of performing a variety of tasks including web browsing, system control, file management, and real-time information retrieval (e.g., weather, news).

2. Introduction
  2.1. Background

In the current era of automation, the demand for intelligent virtual assistants is growing exponentially. While mainstream assistants exist (e.g., Siri, Alexa), they are often cloud-dependent and lack deep integration with the local file system. This project was undertaken to build a customizable, lightweight desktop assistant that operates efficiently on a local machine using Python.

 2.2. Objectives
The primary objectives of this project are:

- To create a voice-controlled interface for desktop operations.
- To reduce manual input through automation of daily tasks.
- To integrate APIs for dynamic data fetching (Weather, News, Wikipedia).
- To ensure modularity so that new features can be added easily.

 3. Technology Stack
The application leverages the following Python libraries and technologies:

| Library/Tool | Version | Purpose |
| :--- | :--- | :--- |
| **Python** | 3.8+ | Core programming language. |
| **pyttsx3** | 2.90 | Offline Text-to-Speech (TTS) engine. |
| **SpeechRecognition** | 3.8+ | Capturing and transcribing audio input. |
| **pyaudio** | 0.2.11 | Interface for audio input via the microphone. |
| **wikipedia-api** | - | Fetching summaries from Wikipedia. |
| **web browser** | Built-in | Opening websites. |
| **os, subprocess** | Built-in | Operating system control (opening files/apps). |
| **requests** | 2.28 | API calls for News/Weather. |
| **datetime** | Built-in | Date and Time reporting. |

 4. System Architecture

The system architecture follows a **Client-Command Pattern** where the user acts as the client and the Python script acts as the command executor.

 4.1. Process Flow Diagram

1. **Wake-up/Activation:** The user activates the assistant via a predetermined wake-up word (e.g., "Jarvis") or by a keyboard shortcut.
2. **Audio Capture:** The system listens to the environment using the PC microphone via the `SpeechRecognition` library.
3. **Transcription:** The audio is converted into text using Google's Speech Recognition API (or offline engines).
4. **Parsing/NLP:** The text string is cleaned and parsed to identify keywords and trigger functions.
5. **Execution:** Based on the parsed command, the system executes a specific function (e.g., `open_browser()`, `tell_time()`).
6. **Feedback:** The system provides auditory or visual feedback using the TTS engine.

 5. Core Features & Functionalities

 5.1. Voice Interaction

- **Text-to-Speech (TTS):** Utilizes the `pyttsx3` library to provide responses in a human-like voice.
- **Speech-to-Text (STT):** Uses the `speech_recognition` library to convert spoken language into executable commands.

 5.2. System Control

- **Hardware Management:** The assistant can control system volume, change screen brightness, and lock the PC.
- **Application Launching:** Capable of launching system applications (e.g., Notepad, Calculator, or Spotify).

 5.3. Web Automation

- **Search Engine Queries:** Allows users to say "Search [query]" to automatically open Google and display results.
- **YouTube Playback:** Directly plays requested songs or videos on YouTube.
- **Social Media Links:** Opens LinkedIn, Instagram, or Twitter instantly upon command.

 5.4. Information Retrieval

- **Current Date/Time:** Provides the current date and time.
- **Weather Updates:** Fetches current weather conditions for any city using the OpenWeatherMap API.
- **Wikipedia Search:** Returns summarized information from Wikipedia.
- **News Headlines:** Fetches the top 5 trending headlines via a News API.
- 
6. Implementation

6.1. Key Code Snippets

Below is a brief explanation of the core functional blocks.

**Initialization of Voice Engine:**

```python
import pyttsx3
engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)  # Index 1 for Female voice
