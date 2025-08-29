import streamlit as st
import os
import json
from prompts import build_tech_questions_prompt
from utils import call_llm_generate, save_candidate_record, split_tech_stack
from dotenv import load_dotenv

load_dotenv()

# Configuration
EXIT_KEYWORDS = {"quit", "exit", "bye", "thank you", "thanks", "end"}
MODEL_NAME = "gpt-4"  # default model name used in the helper; will pass to OpenAI

st.set_page_config(page_title="TalentScout - Hiring Assistant", page_icon="🤖", layout="wide")

# --- Session state initialization ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "candidate" not in st.session_state:
    st.session_state.candidate = {}

st.title("TalentScout — Intelligent Hiring Assistant (AI/ML Intern Assignment)")
st.markdown(
    "This assistant will collect your details, ask about your tech stack, and generate tailored technical questions."
)

# Left: form to collect candidate details
with st.form("candidate_form", clear_on_submit=False):
    st.header("Candidate Details")
    name = st.text_input("Full Name", value=st.session_state.candidate.get("name", ""))
    email = st.text_input("Email", value=st.session_state.candidate.get("email", ""))
    phone = st.text_input("Phone Number", value=st.session_state.candidate.get("phone", ""))
    years_exp = st.text_input("Years of Experience", value=st.session_state.candidate.get("years_experience", ""))
    desired_positions = st.text_input("Desired Position(s) (comma separated)", value=st.session_state.candidate.get("desired_positions", ""))
    current_location = st.text_input("Current Location", value=st.session_state.candidate.get("location", ""))
    tech_stack_input = st.text_area("Tech Stack (languages, frameworks, DBs, tools) — comma separated",
                                    value=st.session_state.candidate.get("tech_stack", ""),
                                    help="Example: Python, Django, React, PostgreSQL, Docker")

    st.write("Would you like the assistant to also record your candidate details (simulated)?")
    store_choice = st.radio("", options=["Yes (simulated)", "No"], index=0)

    submitted = st.form_submit_button("Start Screening")

if submitted:
    # save candidate in session
    st.session_state.candidate = {
        "name": name.strip(),
        "email": email.strip(),
        "phone": phone.strip(),
        "years_experience": years_exp.strip(),
        "desired_positions": desired_positions.strip(),
        "location": current_location.strip(),
        "tech_stack": tech_stack_input.strip()
    }
    st.success("Candidate information saved in session.")
    if store_choice == "Yes (simulated)":
        save_candidate_record(st.session_state.candidate)  # simulated storage to csv
        st.info("Candidate details saved to simulated storage (local csv).")

# Right: chat interface
st.header("Chat with TalentScout")
chat_col, info_col = st.columns([3,1])

with chat_col:
    # display chat history
    for msg in st.session_state.chat_history:
        if msg["role"] == "assistant":
            st.markdown(f"**Assistant:** {msg['content']}")
        else:
            st.markdown(f"**You:** {msg['content']}")

    user_input = st.text_input("Type a message to the assistant (or type 'quit'/'exit' to end):", key="user_input")

    if st.button("Send"):
        text = user_input.strip()
        if text == "":
            st.warning("Please type something.")
        else:
            st.session_state.chat_history.append({"role": "user", "content": text})
            # check for exit
            if any(keyword in text.lower() for keyword in EXIT_KEYWORDS):
                st.session_state.chat_history.append({"role": "assistant",
                                                      "content": "Thank you for your time. We'll review your responses and contact you about next steps."})
            else:
                # If user asks "generate questions" or similar, or they provided tech stack earlier
                if "generate" in text.lower() or "questions" in text.lower() or st.session_state.candidate.get("tech_stack"):
                    techs = split_tech_stack(st.session_state.candidate.get("tech_stack", ""))
                    if not techs:
                        # if candidate didn't provide tech stack earlier, ask for it
                        st.session_state.chat_history.append({"role": "assistant",
                                                              "content": "Please provide your tech stack (comma separated): e.g. Python, Django, React."})
                    else:
                        prompt = build_tech_questions_prompt(techs, name=st.session_state.candidate.get("name", "Candidate"))
                        st.session_state.chat_history.append({"role": "assistant",
                                                              "content": "Generating tailored technical questions for your tech stack... (this may take a few seconds)"})
                        # call LLM
                        try:
                            result_text = call_llm_generate(prompt, model=MODEL_NAME, max_tokens=800)
                        except Exception as e:
                            result_text = f"Sorry, I couldn't generate questions due to an error: {str(e)}"

                        st.session_state.chat_history.append({"role": "assistant", "content": result_text})

                else:
                    # Fallback: attempt to answer or ask clarifying Q
                    fallback_prompt = f"""You are TalentScout assistant. The candidate wrote: "{text}". Provide a concise, helpful response consistent with the assistant's purpose:
 - collect candidate details,
 - prompt for tech stack if missing,
 - generate technical questions on request.
If the user message doesn't fit, ask a single short clarifying question."""
                    try:
                        fallback_resp = call_llm_generate(fallback_prompt, model=MODEL_NAME, max_tokens=250)
                    except Exception as e:
                        fallback_resp = "Sorry — I'm having trouble generating a reply. Please try again later."

                    st.session_state.chat_history.append({"role": "assistant", "content": fallback_resp})

with info_col:
    st.subheader("Assistant Tips")
    st.write("- Say `generate questions` to create tech-specific questions (if tech stack given).")
    st.write("- You can provide a tech stack at any time.")
    st.write("- Type `exit` or `quit` to end the chat gracefully.")
    st.write("---")
    st.subheader("Privacy (Simulated)")
    st.write("We simulate storing candidate data locally (CSV). This is a demo—do not use real sensitive data in public repos.")
    st.write("---")
    st.subheader("Export")
    if st.button("Export Chat to JSON"):
        export = {"candidate": st.session_state.candidate, "chat_history": st.session_state.chat_history}
        st.download_button("Download JSON", json.dumps(export, indent=2), file_name="talentscout_chat.json")

# End of Streamlit app
