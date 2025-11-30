🪞 MirrorJudge – README
📌 Overview

MirrorJudge is a semi-intelligent emotional mirror system that analyzes a person’s facial expressions through a webcam, interprets emotional cues using AI, and responds with philosophical, playful, or sarcastic voice outputs.
The goal is to create a “living mirror” — a digital reflection that reacts to the inside, not the outside.

The project integrates real-time image processing, emotion recognition, AI-based voice feedback, and a custom-designed PCB meant for the future physical version.

🧠 Core Features

Real-time face detection & emotion classification

High-quality voice responses (human-like TTS)

Multiple reaction sets for each emotion (flexible, randomized replies)

A stylized GUI shaped like an old magical mirror

Structured modular Python code:

Core Engine

Image Processing

Emotion Analysis

Audio/TTS

GUI Renderer

Utilities & Configurations

Custom electronics PCB prepared for the future hardware version

Smooth workflow suitable for beginners and expandable for advanced users

🛠️ Tech Stack

Languages:

Python (Primary)

Libraries:

OpenCV – Image capture & face processing

MediaPipe / FER – Emotion recognition

PySide6 / Tkinter – GUI

Edge-TTS / Coqui-AI – Human-like voice output

Numpy, Pillow, Random – Utilities

Electronics:

Custom PCB (ATmega328P-based)

OLED/LCD interface

USB-to-Serial compatibility for future expansion

🏛️ System Architecture
[ Webcam ]
     ↓
[ Python Image Processor ]
     ↓
[ Emotion Classifier ]
     ↓
[ Reaction Selector ]
     ↓
[ Voice Output Engine ]
     ↓
[ GUI – Magical Mirror Window ]

🎨 GUI Concept

Designed as an old fantasy mirror frame

Dark, elegant textures

Soft glow animations

Displays:

User reflection

Detected emotion

Generated quote

Audio feedback indicator

🔊 Audio Output

Human-like voice

Multiple reactions per emotion

Dynamic selection system

Fully modular (easy to swap TTS engines)

💡 Emotion Categories

Current emotional states:

Happy 😄

Sad 😢

Angry 😠

Neutral 😐

Surprised 😲 (optional)

Each category has:

5–15 prewritten reactions

Voice + text support

Customizable user database

📁 Folder Structure
MirrorJudge/
│
├── core/
│   ├── main.py
│   ├── config.py
│   └── utilities.py
│
├── vision/
│   ├── camera.py
│   ├── face_detector.py
│   └── emotion_classifier.py
│
├── audio/
│   ├── tts_engine.py
│   └── responses.py
│
├── gui/
│   ├── window.py
│   └── assets/
│
├── pcb/
│   ├── schematic.pdf
│   ├── pcb_layout.png
│   └── gerber_files/
│
└── README.md

🚀 How to Run

Install requirements:

pip install -r requirements.txt


Run the main program:

python main.py


Make sure your webcam is enabled.

Enjoy the magic 🪞✨

❤️ Status

The project is nearly complete.
Most bugs have been resolved, including:

Emotion accuracy

GUI glitches

Voice synchronization
Only final polishing remains.

🔗 Project Files

Will be published soon (source code + PCB + assets + documentation).

👤 Author

Abdulkarim (Bimo) – Mechatronics Engineer
Creative Robotics & AI Projects
If you’ve got improvements or want to contribute: You’re welcome!

⭐ Show Support

If you like the project, share it, fork it, or leave feedback.
Your ideas help this mirror get smarter 😉