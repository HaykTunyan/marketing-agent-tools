

import streamlit as st
from marketing_agent import run_agent

st.set_page_config(page_title="Syunik Dreams Marketing", page_icon="🏔️")
st.title("Syunik Dreams — Marketing Agent")

kind = st.selectbox(
    "Ի՞նչ ես ուզում գեներացնել",
    ["Instagram post", "Facebook post", "Caption", "Content plan"],
)
topic = st.text_input("Անուն կամ վայր", placeholder="օրինակ՝ Tatev, Khndzoresk, Goris")
extra = st.text_area("Լրացուցիչ մանրամասներ (ոչ պարտադիր)", placeholder="օրինակ՝ ձմեռային թեմա, կարճ տեքստ")

if st.button("Գեներացնել"):
    if not topic.strip():
        st.warning("Գրիր անուն կամ վայր։")
    else:
        filename = topic.strip().lower().replace(" ", "_") + ".md"
        task = (
            f"Read product.txt from the input folder. Then write a {kind} about "
            f"{topic} for the product Syunik Dreams. {extra} "
            f"Save the result to {filename}."
        )
        with st.spinner("Agent-ը գրում է..."):
            result = run_agent(task)
        st.markdown(result)
        st.success(f"Պահված է՝ output/{filename}")