import streamlit as st
import os
from groq import Groq

# --- Page Title ---
st.title("🤖 Usama's Assistant")
st.markdown("I am here to help you, feel free to ask anything!")

# --- API Key Setup (securely load from environment variable) ---
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    st.error("⚠ GROQ_API_KEY not found. Please set it as an environment variable.")
    st.stop()

# Initialize Groq client
try:
    client = Groq(api_key=api_key)
except Exception as e:
    st.error(f"Failed to initialize Groq client. Error: {e}")
    st.stop()

# --- Sidebar Settings ---
st.sidebar.header("⚙ Settings")

# Model selection
model = st.sidebar.selectbox(
    "Choose a Model",
    ["llama-3.1-8b-instant", "llama3-70b-8192"]
)

# Temperature slider (controls creativity)
temperature = st.sidebar.slider(
    "Creativity (temperature)", 0.0, 1.0, 0.7, step=0.1
)

# Clear chat button
if st.sidebar.button("🗑 Clear Chat"):
    st.session_state.messages = []
    st.experimental_rerun()

# --- Chat History ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    avatar = "👤" if message["role"] == "user" else "🤖"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# --- Quick Reply Buttons ---
st.write("💡 Quick Replies:")
col1, col2 = st.columns(2)
with col1:
    if st.button("Tell me a joke 😂"):
        st.session_state.messages.append({"role": "user", "content": "Tell me a joke"})
        st.experimental_rerun()
with col2:
    if st.button("Summarize this chat 📝"):
        st.session_state.messages.append({"role": "user", "content": "Summarize this conversation so far"})
        st.experimental_rerun()

# --- User Input ---
if user_prompt := st.chat_input("Type your message..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_prompt)

    # Assistant response
    with st.chat_message("assistant", avatar="🤖"):
        response_container = st.empty()
        full_response = ""

        with st.spinner("🤔 Thinking..."):
            try:
                chat_completion = client.chat.completions.create(
                    messages=[
                        {"role": m["role"], "content": m["content"]}
                        for m in st.session_state.messages
                    ],
                    model=model,
                    temperature=temperature,
                    stream=True
                )

                for chunk in chat_completion:
                    if chunk.choices[0].delta.content:
                        full_response += chunk.choices[0].delta.content
                        response_container.markdown(full_response + "▌")

                response_container.markdown(full_response)

            except Exception as e:
                full_response = f"⚠ Error: {e}"
                st.error(full_response)

    # Save assistant response
    st.session_state.messages.append({"role": "assistant", "content": full_response})