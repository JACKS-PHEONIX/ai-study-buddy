import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY")

if not HF_API_KEY:
    st.error("HF_API_KEY not found. Check your .env file.")
    st.stop()

# Initialize OpenAI client with Hugging Face endpoint
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_API_KEY,
)

# Using a small, fast model from Hugging Face
MODEL = "HuggingFaceTB/SmolLM3-3B:hf-inference"

# Initialize session state for storing study materials
if 'flashcards' not in st.session_state:
    st.session_state.flashcards = []
if 'quiz_history' not in st.session_state:
    st.session_state.quiz_history = []
if 'current_quiz' not in st.session_state:
    st.session_state.current_quiz = None
if 'quiz_answers' not in st.session_state:
    st.session_state.quiz_answers = {}
if 'quiz_submitted' not in st.session_state:
    st.session_state.quiz_submitted = False
if 'theme' not in st.session_state:
    st.session_state.theme = 'Light'
if 'flipped_cards' not in st.session_state:
    st.session_state.flipped_cards = {}

def parse_flashcard_set(flashcard_text):
    """Parse flashcard text into structured format"""
    cards = []
    lines = flashcard_text.strip().split('\n')
    current_card = {}
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # More flexible parsing
        line_lower = line.lower()
        
        # Check for Front: (case insensitive)
        if line_lower.startswith('front:') or line_lower.startswith('**front**:'):
            # Save previous card if it exists
            if current_card and 'front' in current_card and 'back' in current_card:
                cards.append(current_card)
                current_card = {}
            
            # Extract front text (after "Front:" or "**Front**:")
            if '**' in line:
                current_card['front'] = line.split(':', 1)[1].strip().replace('**', '')
            else:
                current_card['front'] = line.split(':', 1)[1].strip()
        
        # Check for Back: (case insensitive)
        elif line_lower.startswith('back:') or line_lower.startswith('**back**:'):
            # Extract back text
            if '**' in line:
                current_card['back'] = line.split(':', 1)[1].strip().replace('**', '')
            else:
                current_card['back'] = line.split(':', 1)[1].strip()
        
        # Skip card numbers, dashes, etc.
        elif line.startswith('Card') or line == '---' or line.startswith('#'):
            continue
    
    # Add the last card if exists
    if current_card and 'front' in current_card and 'back' in current_card:
        cards.append(current_card)
    
    return cards

def apply_theme(theme_name):
    """Apply custom CSS theme"""
    themes = {
        'Light': {
            'bg': '#ffffff',
            'secondary_bg': '#f0f2f6',
            'text': '#262730',
            'accent': '#ff4b4b',
            'border': '#e0e0e0'
        },
        'Dark': {
            'bg': '#0e1117',
            'secondary_bg': '#262730',
            'text': '#fafafa',
            'accent': '#ff4b4b',
            'border': '#3d3d3d'
        },
        'Blue Night': {
            'bg': '#1a1d2e',
            'secondary_bg': '#16213e',
            'text': '#e8f1f5',
            'accent': '#4fc3f7',
            'border': '#0f3460'
        },
        'Forest': {
            'bg': '#1a2421',
            'secondary_bg': '#2d4031',
            'text': '#e8f5e9',
            'accent': '#66bb6a',
            'border': '#1b5e20'
        },
        'Purple Dream': {
            'bg': '#1a0933',
            'secondary_bg': '#2d1b4e',
            'text': '#f3e5f5',
            'accent': '#ab47bc',
            'border': '#4a148c'
        }
    }
    
    theme = themes.get(theme_name, themes['Light'])
    
    css = f"""
    <style>
        /* Main app background */
        .stApp {{
            background-color: {theme['bg']};
            color: {theme['text']};
        }}
        
        /* Sidebar */
        [data-testid="stSidebar"] {{
            background-color: {theme['secondary_bg']};
        }}
        
        /* Text inputs */
        .stTextInput input, .stTextArea textarea {{
            background-color: {theme['secondary_bg']} !important;
            color: {theme['text']} !important;
            border-color: {theme['border']} !important;
        }}
        
        /* Buttons */
        .stButton button {{
            background-color: {theme['accent']};
            color: white;
            border: none;
            border-radius: 5px;
        }}
        
        .stButton button:hover {{
            opacity: 0.8;
        }}
        
        /* Radio buttons */
        .stRadio label {{
            color: {theme['text']} !important;
        }}
        
        /* Metric cards */
        [data-testid="stMetricValue"] {{
            color: {theme['accent']} !important;
        }}
        
        /* Headers */
        h1, h2, h3 {{
            color: {theme['text']} !important;
        }}
        
        /* Info/Success/Warning boxes */
        .stAlert {{
            background-color: {theme['secondary_bg']} !important;
            border-left-color: {theme['accent']} !important;
        }}
        
        /* Expander */
        .streamlit-expanderHeader {{
            background-color: {theme['secondary_bg']} !important;
            color: {theme['text']} !important;
        }}
        
        /* Download button */
        .stDownloadButton button {{
            background-color: {theme['secondary_bg']} !important;
            color: {theme['text']} !important;
            border: 1px solid {theme['border']} !important;
        }}
        
        /* Slider */
        .stSlider {{
            color: {theme['text']} !important;
        }}
        
        /* Flashcard styling */
        .flashcard {{
            background-color: {theme['secondary_bg']};
            border: 2px solid {theme['border']};
            border-radius: 15px;
            padding: 30px;
            margin: 15px 0;
            min-height: 150px;
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
            cursor: pointer;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }}
        
        .flashcard:hover {{
            transform: translateY(-5px);
            box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        }}
        
        .flashcard-front {{
            font-size: 1.3em;
            font-weight: bold;
            color: {theme['accent']};
        }}
        
        .flashcard-back {{
            font-size: 1.1em;
            color: {theme['text']};
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

def call_ai_model(prompt, max_tokens=512):
    """Generic function to call Hugging Face via OpenAI-compatible API"""
    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens,
            temperature=0.7,
        )
        return completion.choices[0].message.content
    except Exception as e:
        raise Exception(f"AI Model Error: {str(e)}")

def get_ai_explanation(topic):
    """Get detailed explanation of a topic"""
    prompt = f"Explain the following topic in simple, clear terms for a student:\n\n{topic}"
    return call_ai_model(prompt)

def generate_quiz(topic, num_questions=3):
    """Generate quiz questions on a topic"""
    prompt = f"""Generate exactly {num_questions} multiple choice questions about {topic}. 
Format EXACTLY as follows (follow this format strictly):

Q1: [clear question text here]
A) [first option]
B) [second option]
C) [third option]
D) [fourth option]
Correct: A

Q2: [clear question text here]
A) [first option]
B) [second option]
C) [third option]
D) [fourth option]
Correct: B

Make sure each question is numbered Q1, Q2, etc. and has exactly 4 options labeled A, B, C, D.
The correct answer must be on a line starting with "Correct:" followed by the letter (A, B, C, or D).
"""
    return call_ai_model(prompt, max_tokens=1000)

def generate_flashcards(topic, num_cards=5):
    """Generate flashcards for a topic"""
    prompt = f"""Create {num_cards} study flashcards about {topic}. 
You must format EXACTLY like this example (follow this format strictly):

Front: What is photosynthesis?
Back: The process by which plants convert sunlight into energy

Front: Where does photosynthesis occur?
Back: In the chloroplasts of plant cells

Front: What is the chemical equation for photosynthesis?
Back: 6CO2 + 6H2O + light energy → C6H12O6 + 6O2

Now create {num_cards} flashcards about {topic} using the same format. Each flashcard must start with "Front:" followed by a question, then "Back:" followed by the answer. Do not include card numbers, just "Front:" and "Back:".
"""
    return call_ai_model(prompt, max_tokens=1000)

def parse_quiz(quiz_text):
    """Parse quiz text into structured format"""
    questions = []
    lines = quiz_text.strip().split('\n')
    current_question = None
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Check for question (starts with Q followed by number)
        if line.startswith('Q') and ':' in line:
            if current_question:
                questions.append(current_question)
            current_question = {
                'question': line.split(':', 1)[1].strip(),
                'options': {},
                'correct': None
            }
        # Check for options (A), B), C), D))
        elif current_question and line[0] in ['A', 'B', 'C', 'D'] and ')' in line:
            option_letter = line[0]
            option_text = line.split(')', 1)[1].strip()
            current_question['options'][option_letter] = option_text
        # Check for correct answer
        elif current_question and line.lower().startswith('correct:'):
            correct_answer = line.split(':', 1)[1].strip().upper()
            # Extract just the letter (A, B, C, or D)
            for char in correct_answer:
                if char in ['A', 'B', 'C', 'D']:
                    current_question['correct'] = char
                    break
    
    # Add the last question
    if current_question:
        questions.append(current_question)
    
    return questions

def summarize_text(text):
    """Summarize long text"""
    prompt = f"Summarize the following text in clear, concise bullet points:\n\n{text}"
    return call_ai_model(prompt, max_tokens=400)

# Streamlit UI
st.set_page_config(page_title="AI Study Buddy", layout="wide")

# Apply the selected theme
apply_theme(st.session_state.theme)

st.title("📘 AI Study Buddy")
st.write("Your personal AI-powered study assistant")

# Sidebar for navigation
st.sidebar.title("Features")

# Theme selector at the top of sidebar
st.sidebar.markdown("### 🎨 Theme")
theme_option = st.sidebar.selectbox(
    "Choose your theme:",
    ["Light", "Dark", "Blue Night", "Forest", "Purple Dream"],
    index=["Light", "Dark", "Blue Night", "Forest", "Purple Dream"].index(st.session_state.theme)
)

if theme_option != st.session_state.theme:
    st.session_state.theme = theme_option
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("### 📚 Study Modes")

feature = st.sidebar.radio(
    "Choose a study mode:",
    ["Explain Topic", "Generate Quiz", "Create Flashcards", "Summarize Notes", "Review Flashcards"]
)

# Main content area
if feature == "Explain Topic":
    st.header("📖 Topic Explanation")
    topic = st.text_input("What topic do you want to learn about?")
    
    if st.button("Explain", key="explain_btn"):
        if topic.strip() == "":
            st.warning("Please enter a topic.")
        else:
            with st.spinner("Generating explanation... 🤔"):
                try:
                    explanation = get_ai_explanation(topic)
                    st.success("Here's your explanation!")
                    st.write(explanation)
                    
                    # Download button
                    st.download_button(
                        label="📥 Download Explanation",
                        data=explanation,
                        file_name=f"{topic}_explanation.txt",
                        mime="text/plain"
                    )
                except Exception as e:
                    st.error(f"Error: {e}")

elif feature == "Generate Quiz":
    st.header("📝 Interactive Quiz")
    
    # Quiz generation section
    if st.session_state.current_quiz is None:
        topic = st.text_input("Enter a topic for quiz questions:")
        num_questions = st.slider("Number of questions:", 1, 5, 3)
        
        if st.button("Generate Quiz", key="quiz_btn"):
            if topic.strip() == "":
                st.warning("Please enter a topic.")
            else:
                with st.spinner("Creating quiz questions... 🎯"):
                    try:
                        quiz_text = generate_quiz(topic, num_questions)
                        parsed_quiz = parse_quiz(quiz_text)
                        
                        if len(parsed_quiz) > 0:
                            st.session_state.current_quiz = {
                                'topic': topic,
                                'questions': parsed_quiz,
                                'raw_text': quiz_text
                            }
                            st.session_state.quiz_answers = {}
                            st.session_state.quiz_submitted = False
                            st.rerun()
                        else:
                            st.error("Could not parse quiz. Showing raw text instead:")
                            st.text_area("Raw Quiz:", quiz_text, height=400)
                            st.download_button(
                                label="📥 Download Quiz",
                                data=quiz_text,
                                file_name=f"{topic}_quiz.txt",
                                mime="text/plain"
                            )
                    except Exception as e:
                        st.error(f"Error: {e}")
    
    # Interactive quiz taking section
    else:
        quiz = st.session_state.current_quiz
        st.subheader(f"📚 Quiz: {quiz['topic']}")
        
        # Display questions with radio buttons
        for idx, q in enumerate(quiz['questions']):
            st.markdown(f"### Question {idx + 1}")
            st.write(q['question'])
            
            # Create radio button for options
            options_list = [f"{letter}) {text}" for letter, text in sorted(q['options'].items())]
            
            # Get user's answer
            user_answer = st.radio(
                "Select your answer:",
                options_list,
                key=f"q_{idx}",
                index=None
            )
            
            # Store the selected letter
            if user_answer:
                selected_letter = user_answer[0]  # Extract A, B, C, or D
                st.session_state.quiz_answers[idx] = selected_letter
            
            # Show feedback if quiz is submitted
            if st.session_state.quiz_submitted:
                if idx in st.session_state.quiz_answers:
                    user_choice = st.session_state.quiz_answers[idx]
                    correct_answer = q['correct']
                    
                    if user_choice == correct_answer:
                        st.success(f"✅ Correct! The answer is {correct_answer}")
                    else:
                        st.error(f"❌ Incorrect. You chose {user_choice}, but the correct answer is {correct_answer}")
                        st.info(f"Correct answer: {q['options'].get(correct_answer, 'N/A')}")
                else:
                    st.warning("⚠️ You didn't answer this question")
            
            st.markdown("---")
        
        # Submit and score buttons
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if not st.session_state.quiz_submitted:
                if st.button("Submit Quiz", type="primary"):
                    if len(st.session_state.quiz_answers) == 0:
                        st.warning("Please answer at least one question!")
                    else:
                        st.session_state.quiz_submitted = True
                        st.rerun()
        
        with col2:
            if st.session_state.quiz_submitted:
                # Calculate score
                correct_count = sum(
                    1 for idx, answer in st.session_state.quiz_answers.items()
                    if answer == quiz['questions'][idx]['correct']
                )
                total_questions = len(quiz['questions'])
                score_percentage = (correct_count / total_questions * 100) if total_questions > 0 else 0
                
                st.metric("Your Score", f"{correct_count}/{total_questions}", f"{score_percentage:.0f}%")
        
        with col3:
            if st.button("New Quiz", type="secondary"):
                st.session_state.current_quiz = None
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.rerun()
        
        # Download option
        if st.session_state.quiz_submitted:
            st.download_button(
                label="📥 Download Quiz",
                data=quiz['raw_text'],
                file_name=f"{quiz['topic']}_quiz.txt",
                mime="text/plain"
            )

elif feature == "Create Flashcards":
    st.header("🗂️ Flashcard Generator")
    topic = st.text_input("Create flashcards for:")
    num_cards = st.slider("Number of flashcards:", 1, 10, 5)
    
    if st.button("Generate Flashcards", key="flashcard_btn"):
        if topic.strip() == "":
            st.warning("Please enter a topic.")
        else:
            with st.spinner("Creating flashcards... 📇"):
                try:
                    flashcards = generate_flashcards(topic, num_cards)
                    parsed_cards = parse_flashcard_set(flashcards)
                    
                    if len(parsed_cards) > 0:
                        st.success(f"Created {len(parsed_cards)} flashcards!")
                        
                        # Save to session with parsed format
                        st.session_state.flashcards.append({
                            'topic': topic,
                            'cards': flashcards,
                            'parsed_cards': parsed_cards
                        })
                        
                        # Display interactive flashcards
                        st.markdown("### 📚 Your Flashcards (Click to Flip)")
                        for idx, card in enumerate(parsed_cards):
                            card_key = f"new_{len(st.session_state.flashcards)-1}_{idx}"
                            
                            # Check if this card is flipped
                            is_flipped = st.session_state.flipped_cards.get(card_key, False)
                            
                            col1, col2 = st.columns([4, 1])
                            
                            with col1:
                                if is_flipped:
                                    st.markdown(f'<div class="flashcard"><div class="flashcard-back">✅ {card["back"]}</div></div>', unsafe_allow_html=True)
                                else:
                                    st.markdown(f'<div class="flashcard"><div class="flashcard-front">❓ {card["front"]}</div></div>', unsafe_allow_html=True)
                            
                            with col2:
                                if st.button("Flip" if not is_flipped else "Flip Back", key=f"flip_{card_key}"):
                                    st.session_state.flipped_cards[card_key] = not is_flipped
                                    st.rerun()
                        
                        # Download button
                        st.markdown("---")
                        st.download_button(
                            label="📥 Download Flashcards",
                            data=flashcards,
                            file_name=f"{topic}_flashcards.txt",
                            mime="text/plain"
                        )
                    else:
                        # Fallback if parsing fails
                        st.success("Flashcards created!")
                        st.text_area("Your Flashcards:", flashcards, height=400)
                        
                        st.download_button(
                            label="📥 Download Flashcards",
                            data=flashcards,
                            file_name=f"{topic}_flashcards.txt",
                            mime="text/plain"
                        )
                        
                        # Save to session
                        st.session_state.flashcards.append({
                            'topic': topic,
                            'cards': flashcards
                        })
                except Exception as e:
                    st.error(f"Error: {e}")

elif feature == "Summarize Notes":
    st.header("📄 Notes Summarizer")
    st.write("Paste your study notes below to get a concise summary")
    
    notes = st.text_area("Your notes:", height=200)
    
    if st.button("Summarize", key="summarize_btn"):
        if notes.strip() == "":
            st.warning("Please enter some text to summarize.")
        else:
            with st.spinner("Summarizing... 📋"):
                try:
                    summary = summarize_text(notes)
                    st.success("Summary ready!")
                    st.write(summary)
                    
                    # Download button
                    st.download_button(
                        label="📥 Download Summary",
                        data=summary,
                        file_name="notes_summary.txt",
                        mime="text/plain"
                    )
                except Exception as e:
                    st.error(f"Error: {e}")

elif feature == "Review Flashcards":
    st.header("📚 Review Your Flashcards")
    
    if len(st.session_state.flashcards) == 0:
        st.info("No flashcards yet. Create some using the 'Create Flashcards' feature!")
    else:
        for set_idx, card_set in enumerate(st.session_state.flashcards):
            with st.expander(f"📌 {card_set['topic']}", expanded=False):
                
                # Check if we have parsed cards
                if 'parsed_cards' in card_set and len(card_set['parsed_cards']) > 0:
                    st.markdown("### Interactive Flashcards (Click to Flip)")
                    
                    # Add shuffle and reset buttons
                    col1, col2, col3 = st.columns([1, 1, 2])
                    with col1:
                        if st.button("🔄 Reset All", key=f"reset_{set_idx}"):
                            # Clear all flipped states for this set
                            for card_idx in range(len(card_set['parsed_cards'])):
                                card_key = f"review_{set_idx}_{card_idx}"
                                if card_key in st.session_state.flipped_cards:
                                    del st.session_state.flipped_cards[card_key]
                            st.rerun()
                    
                    with col2:
                        if st.button("👁️ Show All", key=f"showall_{set_idx}"):
                            # Flip all cards to show answers
                            for card_idx in range(len(card_set['parsed_cards'])):
                                card_key = f"review_{set_idx}_{card_idx}"
                                st.session_state.flipped_cards[card_key] = True
                            st.rerun()
                    
                    st.markdown("---")
                    
                    # Display each card
                    for card_idx, card in enumerate(card_set['parsed_cards']):
                        card_key = f"review_{set_idx}_{card_idx}"
                        is_flipped = st.session_state.flipped_cards.get(card_key, False)
                        
                        col1, col2 = st.columns([4, 1])
                        
                        with col1:
                            if is_flipped:
                                st.markdown(f'<div class="flashcard"><div class="flashcard-back">✅ {card["back"]}</div></div>', unsafe_allow_html=True)
                            else:
                                st.markdown(f'<div class="flashcard"><div class="flashcard-front">❓ {card["front"]}</div></div>', unsafe_allow_html=True)
                        
                        with col2:
                            if st.button("Flip" if not is_flipped else "Flip Back", key=f"flip_{card_key}"):
                                st.session_state.flipped_cards[card_key] = not is_flipped
                                st.rerun()
                    
                else:
                    # Fallback to text display
                    st.text_area(f"Flashcards:", card_set['cards'], height=300, key=f"review_text_{set_idx}")
                
                # Download button for each flashcard set
                st.markdown("---")
                st.download_button(
                    label="📥 Download These Flashcards",
                    data=card_set['cards'],
                    file_name=f"{card_set['topic']}_flashcards.txt",
                    mime="text/plain",
                    key=f"download_{set_idx}"
                )

# Footer
st.sidebar.markdown("---")
st.sidebar.info(f"📊 Flashcard Sets: {len(st.session_state.flashcards)}")
st.sidebar.info(f"📝 Quizzes Taken: {len(st.session_state.quiz_history)}")
st.sidebar.markdown("---")
st.sidebar.caption(f"🤖 Using model: {MODEL}")