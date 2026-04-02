# Perpetuity AI

**Intelligent Research. Powered by Trusted Sources.**

Perpetuity AI is not a chatbot. It is a new category of AI tool — a Verification-Based Intelligent Research Platform that searches across multiple sources simultaneously, scores the reliability of every answer, and delivers results through a personalised AI companion with voice.

---

## What Makes It Different

| Feature | Description |
|---|---|
| Multi-Source Search | Searches Web, News, Wikipedia, YouTube, Markets, Books, Crypto, and Country data simultaneously |
| Trust Score | Cross-source consistency algorithm — scores every answer 0 to 100 for reliability |
| AI Companion | 6 named personalities (Aria, Nova, Sage, Max, Leo, Zara) — choose your research partner |
| Voice Input | Speak your question using browser-native speech recognition |
| Voice Response | Companion speaks the answer back to you |
| Image Results | Visual results grid for every search query |
| Model Selector | Switch between Fast, Smart, and Advanced AI models |
| Transparent Citations | Every claim is sourced and linked |

---

## APIs Used

All free — sourced from the public-apis/public-apis GitHub repository.

| Source | Purpose | Key Required |
|---|---|---|
| DuckDuckGo | Web search and images | No |
| Wikipedia REST API | Encyclopedia summaries | No |
| YouTube RSS | Video results | No |
| Open Library | Books and research | No |
| CoinGecko | Live cryptocurrency prices | No |
| REST Countries | Country information | No |
| NewsAPI | News headlines | Free tier |
| Marketaux | Finance news with sentiment | Free tier |

---

## Setup
```bash
git clone https://github.com/YOUR_USERNAME/perpetuity-ai
cd perpetuity-ai
pip install -r requirements.txt
cp .env.template .env
streamlit run app.py
```

Add your API keys to the `.env` file before running.

---

## Project Structure
```
perpetuity-ai/
├── app.py             Main application — Streamlit UI
├── search_engine.py   Multi-source search across 9 APIs
├── trust_engine.py    Trust and accuracy scoring algorithm
├── companion.py       AI companion with 6 personalities and voice
├── requirements.txt
└── .env.template
```

---

## Roadmap

- [x] Phase 1 — Multi-source search engine
- [x] Phase 2 — Trust score and transparent citations
- [x] Phase 3 — AI companion with voice input and output
- [x] Phase 4 — Image results and model selector
- [ ] Phase 5 — Animated companion face
- [ ] Phase 6 — User accounts and memory
- [ ] Phase 7 — Mobile app and monetisation

---

## Inspiration

Built as a response to two problems — the information reliability crisis and the cold, transactional AI experience. Perpetuity AI makes research feel personal, trustworthy, and intelligent.

---

Solo founder project. Built for the future of AI-powered research.
```

---

## Topics / Tags
```
ai streamlit research python nlp search-engine trust-score voice-assistant multi-source wikipedia newsapi open-source
```

---

## GitHub About Box
```
AI-powered research platform with multi-source search, trust scoring, voice input, and personalised AI companion. Built with Streamlit and Python.
