# 📘 AI Study Buddy

An interactive AI-powered study assistant that helps students learn more effectively through explanations, quizzes, flashcards, and summaries.

![AI Study Buddy](screenshot.png)
*Add a screenshot of your app here*

## ✨ Features

- 📖 **AI Explanations** - Get simple, clear explanations of any topic
- 📝 **Interactive Quizzes** - Take quizzes with instant scoring and feedback
- 🗂️ **Flashcards** - Generate and review flashcards with flip animations
- 📄 **Notes Summarizer** - Summarize long text into key points
- 🎨 **5 Custom Themes** - Light, Dark, Blue Night, Forest, and Purple Dream
- 💾 **Download Materials** - Save all your study content as text files

## 🛠️ Tech Stack

- **Python** - Programming language
- **Streamlit** - Web framework
- **Hugging Face** - AI model API
- **OpenAI SDK** - API integration

## 📦 Installation & Setup

1. **Clone the repository**
```bash
   git clone https://github.com/YOUR_USERNAME/ai-study-buddy.git
   cd ai-study-buddy
```

2. **Install dependencies**
```bash
   pip install -r requirements.txt
```

3. **Set up your API key**
   - Create a `.env` file in the project root
   - Add your Hugging Face API key:
```
     HF_API_KEY=your_api_key_here
```
   - Get a free API key at [Hugging Face](https://huggingface.co/)

4. **Run the app**
```bash
   streamlit run src/app.py
```

5. **Open in browser**
   - The app will automatically open at `http://localhost:8501`

## 🎯 How to Use

1. **Choose a theme** from the sidebar (Light, Dark, Blue Night, Forest, or Purple Dream)
2. **Select a study mode** (Explain Topic, Quiz, Flashcards, Summarize, Review)
3. **Enter your topic** and let AI help you study!
4. **Download** your study materials for offline use

## 🚀 Future Improvements

- [ ] Database storage for permanent data
- [ ] Spaced repetition system for flashcards
- [ ] File upload support (PDFs, documents)
- [ ] User authentication
- [ ] Study streak tracker
- [ ] Export to Anki format

## 📝 License

MIT License - feel free to use this project for learning!

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

## 👨‍💻 Author

Your Name - [Your GitHub Profile](https://github.com/YOUR_USERNAME)

---

Made with ❤️ using Python and Streamlit