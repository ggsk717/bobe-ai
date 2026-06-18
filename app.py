import streamlit as st
from google import genai
from google.genai import types

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Bobe AI", page_icon="✨", layout="centered")
st.title("✨ Bobe")

# --- SIDEBAR & SETTINGS ---
with st.sidebar:
    st.header("⚙️ Settings")
    api_key = st.text_input("Enter your Gemini API Key:", type="password")
    st.markdown("[Get a free API key here](https://aistudio.google.com/app/apikey)")
    
    st.divider()
    
    # Reset button to wipe chat memory
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# --- INITIALIZE CHAT HISTORY ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- DISPLAY CHAT HISTORY ---
for message in st.session_state.messages:
    avatar = "🧑‍💻" if message["role"] == "user" else "✨"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# --- HANDLE NEW USER INPUT ---
if prompt := st.chat_input("Message Bobe..."):
    if not api_key:
        st.warning("Please enter your Gemini API Key in the sidebar.")
        st.stop()

    # 1. Display user message immediately
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    try:
        # 2. Initialize the Google GenAI client
        client = genai.Client(api_key=api_key)
        
        # 3. Format history for the new SDK
        formatted_contents = []
        for msg in st.session_state.messages:
            role = "user" if msg["role"] == "user" else "model"
            formatted_contents.append({
                "role": role, 
                "parts": [{"text": msg["content"]}]
            })
            
        with st.chat_message("assistant", avatar="✨"):
            response_placeholder = st.empty()
            full_response = ""
            
            # 4. Set up live Google Search tool grounding
            search_tool = types.Tool(google_search=types.GoogleSearch())
            
            # 5. Define Bobe's precise identity rules
            bobe_rules = (
                "Your name is Bobe. You are a highly intelligent, real-time capable, and friendly AI assistant. "
                "CRITICAL RULE: If the user asks 'What is your name?', 'Who are you?', or anything similar, "
                "you must explicitly answer with 'My name is Bobe' or 'I am Bobe'."
            )
            
            # 6. Stream response with the updated configuration
            response_stream = client.models.generate_content_stream(
                model="gemini-2.5-flash",
                contents=formatted_contents,
                config=types.GenerateContentConfig(
                    tools=[search_tool],
                    system_instruction=bobe_rules
                )
            )
            
            # 7. Render text chunk by chunk for the typing effect
            for chunk in response_stream:
                if chunk.text:
                    full_response += chunk.text
                    response_placeholder.markdown(full_response + "▌")
            
            response_placeholder.markdown(full_response)
            
        # 8. Save the AI response to memory
        st.session_state.messages.append({"role": "assistant", "content": full_response})

    except Exception as e:
        st.error(f"An error occurred: {e}")