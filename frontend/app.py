import streamlit as st
import sys
import os

# Add project root to path
sys.path.append(
    os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            ".."
        )
    )
)

from backend.rag import ask_rag

# Page Config
st.set_page_config(
    page_title="Enterprise RAG Chatbot",
    page_icon="🤖",
    layout="wide"
)

# Title
st.title("🤖 Enterprise RAG Chatbot")
st.write("Secure AI Assistant with RAG + RBAC")

# Session State
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar Dashboard
st.sidebar.title("📊 Admin Dashboard")

st.sidebar.write(
    f"Current Role: {st.session_state.get('role', 'Not Logged In')}"
)

st.sidebar.write(
    f"Total Messages: {len(st.session_state.messages)}"
)

os.makedirs("data", exist_ok=True)

pdf_count = len(
    [
        f for f in os.listdir("data")
        if f.endswith(".pdf")
    ]
)

st.sidebar.write(
    f"Uploaded PDFs: {pdf_count}"
)

# PDF Upload
uploaded_file = st.sidebar.file_uploader(
    "Upload PDF",
    type=["pdf"]
)

if uploaded_file is not None:

    save_path = os.path.join(
        "data",
        uploaded_file.name
    )

    with open(save_path, "wb") as f:

        f.write(
            uploaded_file.getbuffer()
        )

    st.sidebar.success(
        f"{uploaded_file.name} uploaded successfully!"
    )

# Dummy Users
users = {
    "hr@company.com": {
        "password": "1234",
        "role": "hr"
    },
    "finance@company.com": {
        "password": "1234",
        "role": "finance"
    },
    "engineering@company.com": {
        "password": "1234",
        "role": "engineering"
    },
    "employee@company.com": {
        "password": "1234",
        "role": "general"
    }
}

# Login
if not st.session_state.logged_in:

    st.subheader("🔐 Login")

    email = st.text_input("Email")

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        if email in users:

            if users[email]["password"] == password:

                st.session_state.logged_in = True

                st.session_state.role = users[email]["role"]

                st.success(
                    f"Logged in as {st.session_state.role}"
                )

                st.rerun()

            else:

                st.error("Wrong Password")

        else:

            st.error("User Not Found")

else:

    st.success(
        f"Logged in as {st.session_state.role}"
    )

    if st.button("Logout"):

        st.session_state.logged_in = False

        st.session_state.messages = []

        st.rerun()

    # Display chat history
    for message in st.session_state.messages:

        with st.chat_message(
            message["role"]
        ):

            st.markdown(
                message["content"]
            )

    # Chat Input
    prompt = st.chat_input(
        "Ask your question..."
    )

    if prompt:

        st.session_state.messages.append(
            {
                "role": "user",
                "content": prompt
            }
        )

        with st.chat_message("user"):

            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner(
                "Searching company documents..."
            ):

                answer, sources = ask_rag(
                    prompt,
                    st.session_state.role,
                    st.session_state.messages
                )

                st.markdown(answer)

                if sources:

                    st.markdown(
                        "### 📚 Sources"
                    )

                    for source in sources:

                        st.write(source)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )