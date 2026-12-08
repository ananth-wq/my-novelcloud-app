import streamlit as st

st.set_page_config(page_title="NovelCloud Studio", page_icon="📖", layout="wide")

# Check if an API key is configured in Streamlit Secrets (optional for now)
api_key = None
try:
    api_key = st.secrets.get("GEMINI_API_KEY", None)
except Exception:
    api_key = None

st.title("📖 NovelCloud — Interactive Story & Chat Studio")
st.caption("Branching story reader & AI storytelling assistant")

with st.sidebar:
    st.header("Story Settings")
    genre = st.selectbox(
        "Choose Genre",
        ["Historical Mystery", "Sci-Fi Noir", "Atmospheric Folk Tale"],
    )
    mode = st.radio(
        "Engine Mode",
        ["Built-in Demo (No Key Required)", "Live AI (Requires st.secrets)"],
    )
    if mode.startswith("Live AI") and not api_key:
        st.warning("No `GEMINI_API_KEY` found in `st.secrets` yet. Add it later in Streamlit Cloud Secrets to enable live AI replies.")
    elif api_key:
        st.success("`GEMINI_API_KEY` detected in `st.secrets`.")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Welcome to NovelCloud! Pick a genre on the left and type a scene prompt, choice, or question to continue the story.",
        }
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Write the next action, dialogue, or scene idea...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    reply = ""
    if mode.startswith("Live AI") and api_key:
        try:
            from google import genai

            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=(
                    f"You are an interactive {genre} novel co-writer. "
                    f"Continue the narrative vividly in 2 short paragraphs and offer 2 choices.\n"
                    f"User input: {prompt}"
                ),
            )
            reply = response.text or "No response generated."
        except Exception as exc:
            reply = f"AI generation error: {exc}"
    else:
        reply = (
            f"**[{genre} — Demo Mode]** You wrote: *\"{prompt}\"*\n\n"
            "The scene shifts quietly as a clue surfaces—an unmarked envelope resting beside a brass lamp. "
            "Do you **(A) inspect the seal closely** or **(B) ask who left it behind**? "
            "*(Add `GEMINI_API_KEY` to Streamlit Secrets later to switch on live AI generation.)*"
        )

    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.markdown(reply)
