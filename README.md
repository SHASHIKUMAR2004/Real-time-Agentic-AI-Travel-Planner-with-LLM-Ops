# 🏛️ Telangana Tourism AI – Smart Travel Planning

An AI-powered tourism platform for Telangana, India, featuring personalized itineraries, multilingual content, AI-generated posters, interactive chatbot, and real-time maps—all in a beautiful web interface.

---

## ✨ Key Features

1. **Personalized Travel Itinerary Generator**
   - Input: Days, interests (heritage, food, nature, etc.), destination, preferred language (English, Telugu, Hindi, Urdu)
   - Output: Day-wise travel plan with places, events, and activities

2. **Bilingual & Multilingual Descriptions**
   - Generates natural language content in English, Telugu, Hindi, and more
   - Powered by NLLB-200 for translation

3. **AI Visual Content Generation**
   - Create artistic tourism posters using Stable Diffusion
   - Posters tailored to your interests and destination

4. **Interactive Chatbot**
   - Conversational AI answers tourism queries (travel tips, transport, food, culture, etc.)
   - Supports English, Telugu, and Hindi

5. **Open Source Map & Routing Integration**
   - Interactive OpenStreetMap (Leaflet.js) for all destinations
   - Dynamic geocoding (Photon) centers map on your chosen place
   - Route planner: Get directions between any two places in Telangana

6. **🎤 Voice Input & Output (NEW!)**
   - **Speech-to-Text**: Speak your travel interests in English, Telugu, Hindi, or Urdu
   - **Text-to-Speech**: AI responses are spoken aloud in your preferred language
   - **Voice Chatbot**: Have natural conversations with voice commands
   - **Browser-based**: Works in modern browsers (Chrome, Edge, Safari)

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js (optional, for advanced frontend dev)
- CUDA-compatible GPU (optional, for faster image generation)
- GROQ API key (for LLM/chatbot)

### Installation

```bash
git clone <repository-url>
cd major-demo
```

**Backend:**
```bash
cd backend
pip install -r requirements.txt
# Add your GROQ API key to .env
echo "GROQ_API_KEY=your_groq_api_key_here" > .env
uvicorn main:app --reload
```

**Frontend:**
- Open `frontend/index.html` in your browser
- Or run a local server: `cd frontend && python -m http.server 8080`

---

## 🏗️ Project Structure

```
major-demo/
├── backend/
│   ├── ai/
│   ├── data/
│   ├── generated_images/
│   ├── main.py
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── index.html
│   ├── script.js
│   └── style.css
└── README.md
```

---

## 🌐 Supported Languages

- English (default)
- Telugu (local)
- Hindi, Urdu (national/historical)
- Additional Indian languages supported for translation

---

## 🎤 Voice Features

### Speech-to-Text Input
- **Itinerary Generation**: Click "Voice Input" and speak your travel interests
- **Chatbot**: Use the microphone button next to chat input
- **Language Support**: English, Telugu, Hindi, Urdu
- **Browser Compatibility**: Chrome, Edge, Safari (modern versions)

### Text-to-Speech Output
- **Automatic**: AI responses are spoken aloud
- **Language Matching**: Speech matches your selected language
- **Natural Voices**: Uses browser's built-in voice synthesis

### Usage Tips
1. **Allow microphone access** when prompted by your browser
2. **Speak clearly** and wait for the "listening" indicator
3. **Use simple phrases** like "I want to see temples and eat local food"
4. **Check browser compatibility** - voice features work best in Chrome

---

## 🔧 API Endpoints

- `GET /` – Health check
- `GET /model-status` – Model status
- `POST /generate-itinerary` – Generate itinerary
- `POST /generate-place-description` – Place info
- `POST /generate-poster` – Start poster generation
- `GET /poster-status/{task_id}` – Poster status
- `POST /chatbot` – Chatbot Q&A

---

## 🗺️ Map & Routing

- **OpenStreetMap + Leaflet.js**: Interactive, open source maps
- **Photon (komoot.io)**: Free, open source geocoding (no API key needed)
- **Leaflet Routing Machine**: Visual route planning between any two places

---

## 🧪 Testing

```bash
cd backend
python test_multilingual.py
```

---

## 🛠️ Troubleshooting

- **Model not loading?** Check RAM/GPU, dependencies, and .env
- **Poster not generating?** Ensure Stable Diffusion model is downloaded and backend is running
- **Map not updating?** Check browser console for JS errors, ensure internet connection for map tiles

---

## 🤝 Contributing

1. Fork the repo
2. Create a feature branch
3. Make changes and add tests
4. Submit a pull request

---

## 📄 License

MIT License

---

## 🙏 Acknowledgments

- Telangana Tourism (inspiration)
- Facebook AI (NLLB-200)
- Stability AI (Stable Diffusion)
- Groq (LLM API)
- OpenStreetMap, Photon, Leaflet.js

---

**Built with ❤️ to showcase the beauty and culture of Telangana!** 