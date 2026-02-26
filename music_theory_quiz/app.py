import random
import streamlit as st
from streamlit_extras.let_it_rain import rain

st.set_page_config(page_title="Scale Degree Quiz")

# ----------------------------
# THEORY CORE
# ----------------------------

natural_notes = ["C", "D", "E", "F", "G", "A", "B"]

semitone_map = {
    "C": 0, "C#": 1, "Db": 1,
    "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "Fb": 4, "E#": 5,
    "F": 5, "F#": 6, "Gb": 6,
    "G": 7, "G#": 8, "Ab": 8,
    "A": 9, "A#": 10, "Bb": 10,
    "B": 11, "Cb": 11, "B#": 0
}

scale_patterns = {
    "Major": [0, 2, 4, 5, 7, 9, 11],
    "Minor (Natural)": [0, 2, 3, 5, 7, 8, 10],
    "Minor (Harmonic)": [0, 2, 3, 5, 7, 8, 11],
    "Minor (Melodic Ascending)": [0, 2, 3, 5, 7, 9, 11],
}

degree_names = [
    "first", "second", "third", "fourth",
    "fifth", "sixth", "seventh"
]

major_keys = [
    "C", "G", "D", "A", "E", "B", "F#", "C#",
    "F", "Bb", "Eb", "Ab", "Db", "Gb", "Cb"
]

minor_keys = [
    "A", "E", "B", "F#", "C#", "G#", "D#", "A#",
    "D", "G", "C", "F", "Bb", "Eb", "Ab"
]


def note_semitone(note):
    return semitone_map[note]


def build_diatonic_letters(root):
    root_letter = root[0]
    start_index = natural_notes.index(root_letter)
    return [natural_notes[(start_index + i) % 7] for i in range(7)]


def build_scale(root, pattern):
    letters = build_diatonic_letters(root)
    root_semitone = note_semitone(root)

    scale = []
    for i, letter in enumerate(letters):
        target = (root_semitone + pattern[i]) % 12
        natural = semitone_map[letter]
        diff = (target - natural + 12) % 12

        if diff == 0:
            scale.append(letter)
        elif diff == 1:
            scale.append(letter + "#")
        elif diff == 11:
            scale.append(letter + "b")
        elif diff == 2:
            scale.append(letter + "##")
        elif diff == 10:
            scale.append(letter + "bb")
        else:
            scale.append(letter)

    return scale


# ----------------------------
# QUIZ GENERATION
# ----------------------------

def generate_question(scale_type):
    is_major = scale_type == "Major"
    root = random.choice(major_keys if is_major else minor_keys)

    pattern = scale_patterns[scale_type]
    scale = build_scale(root, pattern)

    degree_index = random.randint(0, 6)
    correct_answer = scale[degree_index]

    choices = set([correct_answer])
    while len(choices) < 4:
        choices.add(random.choice(scale))

    choices = list(choices)
    random.shuffle(choices)

    return {
        "text": (
            f"Which note is the {degree_names[degree_index]} "
            f"scale degree in the key of {root} {scale_type.lower()}?"
        ),
        "correct": correct_answer,
        "choices": choices,
    }


def generate_quiz(scale_type):
    return [generate_question(scale_type) for _ in range(5)]


# ----------------------------
# SESSION STATE INIT
# ----------------------------

if "quiz" not in st.session_state:
    st.session_state.quiz = None

if "answers" not in st.session_state:
    st.session_state.answers = {}

if "score" not in st.session_state:
    st.session_state.score = 0


# ----------------------------
# UI
# ----------------------------

st.title("Scale Degree Quiz")

scale_type = st.selectbox(
    "Scale Type",
    list(scale_patterns.keys())
)

if st.button("Start New Quiz"):
    st.session_state.quiz = generate_quiz(scale_type)
    st.session_state.answers = {}
    st.session_state.score = 0

if st.session_state.quiz:

    for i, q in enumerate(st.session_state.quiz):

        st.markdown(f"### Question {i+1}")
        st.write(q["text"])

        selected = st.radio(
            "Select an answer:",
            q["choices"],
            index=None,
            key=f"q_{i}"
        )

        if selected is not None:

            # Only score first time question is answered
            if i not in st.session_state.answers:
                st.session_state.answers[i] = selected
                if selected == q["correct"]:
                    st.session_state.score += 1

            # Feedback
            if selected == q["correct"]:
                st.success("Correct.")
            else:
                st.error(f"Incorrect. Correct answer: {q['correct']}")

        st.divider()

    if len(st.session_state.answers) == 5:
        st.subheader(f"Final Score: {st.session_state.score} / 5")
        if st.session_state.score == 5:
            rain(emoji="🎵", font_size=54, falling_speed=7, animation_length="infinite")

            