import streamlit as st
import os
import google.generativeai as genai
import time
from dotenv import load_dotenv
from rag_engine import RAGEngine
import difflib
import re

# Load environment variables
load_dotenv()

# Configure page
st.set_page_config(page_title="UKIL.AI - Legal Search", page_icon="⚖️", layout="wide")

# Custom CSS for better styling
st.markdown("""
<style>
    .reportview-container {
        background: #f0f2f6;
    }
    .chat-message {
        padding: 1.5rem; border-radius: 0.5rem; margin-bottom: 1rem; display: flex
    }
    .chat-message.user {
        background-color: #2b313e; color: #ffffff
    }
    .chat-message.bot {
        background-color: #ffffff; color: #000000; border: 1px solid #e0e0e0
    }
    .source-box {
        border-left: 4px solid #d77800;
        background-color: #f9f9f9;
        padding: 10px;
        margin-top: 10px;
        font-size: 0.9em;
    }
    h3 { margin-top: 0; }
    /* Hide sidebar page navigation */
    [data-testid="stSidebarNav"] {
        display: none;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar - Search History
with st.sidebar:
    st.title("📜 Search History")
    
    # Initialize search history in session state
    if "search_history" not in st.session_state:
        st.session_state.search_history = []
    
    # Clear history button
    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state.search_history = []
        st.session_state.messages = []
        st.rerun()
    
    st.divider()
    
    # Display history
    if st.session_state.search_history:
        st.caption(f"Total Searches: {len(st.session_state.search_history)}")
        for i, query in enumerate(reversed(st.session_state.search_history[-10:])):
            # Show last 10 searches, most recent first
            if st.button(f"🔍 {query[:40]}..." if len(query) > 40 else f"🔍 {query}", 
                        key=f"history_{i}", use_container_width=True):
                # Rerun the query when clicked
                st.session_state.messages = []
                st.session_state.rerun_query = query
                st.rerun()
    else:
        st.info("No search history yet")
    
    st.divider()
    st.caption("🔧 [Admin Panel](/Admin)")

st.title("⚖️ UKIL.AI - Bangladesh Legal Assistant")
st.markdown("Ask any legal question, and I will find the relevant laws and explain them to you.")

# Initialize Components
# Version bump forces cache clear when DB is updated
@st.cache_resource
def get_engine(_version="v6_multilingual_bengali_fixed"):
    return RAGEngine()

@st.cache_resource
def setup_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error("Google API Key not found. Please set GOOGLE_API_KEY in .env file.")
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel('gemini-2.0-flash')

try:
    engine = get_engine()
    model = setup_gemini()
except Exception as e:
    st.error(f"Initialization Error: {e}")
    st.stop()

# Chat Logic
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Check if we need to rerun a query from history
if "rerun_query" in st.session_state:
    prompt = st.session_state.rerun_query
    del st.session_state.rerun_query
else:
    # User Input
    prompt = st.chat_input("Ex: What is the punishment for murder?")

if prompt:
    # Add to search history (avoid duplicates)
    if prompt not in st.session_state.search_history:
        st.session_state.search_history.append(prompt)
    
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Bot Response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        with st.spinner("Analyzing laws..."):
            # 0. Smart Query Correction
            corrected_prompt = prompt
            
            # Check for Bengali first to skip correction (LLM might strip Bengali)
            import re
            has_bengali = bool(re.search(r'[\u0980-\u09FF]', prompt))
            
            if not has_bengali:
                try:
                    correction_resp = model.generate_content(
                        f"Correct standard English spelling errors in this query. Output ONLY the corrected text, no markdown, no quotes. Keep legal terminology as is. Query: {prompt}"
                    )
                    corrected_text = correction_resp.text.strip()
                    if corrected_text.lower() != prompt.lower():
                        corrected_prompt = corrected_text
                except Exception:
                    pass
            
            # 1. Retrieve Context with query preprocessing
            search_query = corrected_prompt
            import re
            
            # Check if query contains Bengali characters
            has_bengali = bool(re.search(r'[\u0980-\u09FF]', corrected_prompt))
            
            # Initialize filters
            target_act_id = None
            target_section_id = None
            detected_acts = []
            
            # Get all act titles from database dynamically (Valid for both English and Bengali paths)
            all_acts = engine.get_all_acts()
            
            # Only do preprocessing for English queries
            if not has_bengali:
                section_match = re.search(r'section\s+(\d+|[IVXLCDM]+)', corrected_prompt, re.IGNORECASE)
                if section_match:
                    section_num = section_match.group(1)
                    
                    # Find which acts are mentioned in the query
                    detected_acts = []
                    query_lower = corrected_prompt.lower()
                    
                    for act_title in all_acts.keys():
                        clean_title = act_title.lower()
                        clean_title = clean_title.replace("the ", "").split(",")[0].strip()
                        clean_title = clean_title.replace("act", "").replace("ordinance", "").replace("code", "").strip()
                        
                        if len(clean_title) > 3:
                            # Token-based fuzzy matching
                            act_tokens = clean_title.split()
                            query_tokens = query_lower.split()
                            
                            # Check if valid act tokens are present in query (fuzzy)
                            matches = 0
                            for at in act_tokens:
                                # Find closest match in query tokens
                                close_matches = difflib.get_close_matches(at, query_tokens, n=1, cutoff=0.8)
                                if close_matches:
                                    matches += 1
                                elif at in query_lower: # Substring fallback
                                    matches += 1
                            
                            # Strictness: All tokens must match (fuzzily)
                            if len(act_tokens) >= 2 and matches >= len(act_tokens):
                                detected_acts.append(act_title)
                            elif len(act_tokens) == 1 and matches == 1:
                                detected_acts.append(act_title)
                    
                    # Build enhanced query
                    target_act_id = None
                    target_section_id = None
                    
                    if detected_acts:
                        act_name = detected_acts[0]
                        # Resolve Act ID from title
                        target_act_id = all_acts.get(act_name)
                        target_section_id = section_num
                        
                        topic_keywords = ""
                        
                        if 'muslim family' in act_name.lower():
                            topic_map = {'7': ' talaq divorce', '6': ' polygamy marriage', '8': ' dissolution divorce'}
                            topic_keywords = topic_map.get(section_num, '')
                        elif 'penal code' in act_name.lower():
                            penal_topics = {
                                '300': ' murder culpable homicide', '302': ' punishment death murder',
                                '304': ' culpable homicide', '307': ' attempt murder',
                                '376': ' rape sexual assault', '378': ' theft', '379': ' punishment theft',
                                '380': ' theft dwelling', '406': ' criminal breach trust',
                                '420': ' cheating fraud', '499': ' defamation'
                            }
                            topic_keywords = penal_topics.get(section_num, '')
                        
                        
                        search_query = f"Section {section_num} {act_name}{topic_keywords}"
                        st.toast(f"✅ Found: {act_name} Section {section_num}", icon="✅")
                    else:
                        search_query = f"Section {section_num}"
                        st.toast(f"🔍 Searching: {search_query}", icon="🔍")
            else:
                # For Bengali queries:
                bengali_part = re.findall(r'[\u0980-\u09FF\s]+', corrected_prompt)
                bengali_text = " ".join(bengali_part).strip()
                
                section_match = re.search(r'section\s+(\d+|[\u09E6-\u09EF]+)', corrected_prompt, re.IGNORECASE)
                section_num = section_match.group(1) if section_match else ""
                
                search_query = f"{bengali_text} Section {section_num}".strip()
                st.toast(f"🔍 Searching: {search_query}", icon="🌐")
                
                # Dynamic Hard Filtering for Bengali Acts
                detected_bengali_act = None
                
                # Iterate through all acts to find if a Bengali title matches the query
                for act_title_raw, a_id in all_acts.items():
                    # Check if the title is Bengali (e.g. contains Bengali unicodes)
                    if not re.search(r'[\u0980-\u09FF]', act_title_raw):
                        continue
                        
                    # Normalize title for matching: removal of common suffixes might be needed but
                    # usually full title match substring is safer for Bengali
                    clean_act_title = act_title_raw.strip()
                    
                    # Search if act title exists in the corrected query
                    # We use a simple substring check. 
                    # Might need basic normalization (remove spaces/punctuation)
                    if clean_act_title in corrected_prompt:
                        detected_bengali_act = act_title_raw
                        target_act_id = a_id
                        target_section_id = section_num
                        break
                    
                    # Fallback: Check without "আইন, সাল" if needed. 
                    # E.g. "জগন্নাথ বিশ্ববিদ্যালয় আইন" instead of full "জগন্নাথ বিশ্ববিদ্যালয় আইন, ২০০৫"
                    # But simpler is better first.
                    
                    # Fallback 2: Check main keywords? 
                    # "জগন্নাথ বিশ্ববিদ্যালয়" in query?
                    title_root = clean_act_title.split(',')[0].strip() # Remove Year
                    if len(title_root) > 5 and title_root in corrected_prompt:
                         detected_bengali_act = act_title_raw
                         target_act_id = a_id
                         target_section_id = section_num
                         st.toast(f"✅ Detected Act: {title_root}", icon="🇧🇩")
                         break
                
                if target_act_id and target_section_id:
                     st.toast(f"✅ Found: {detected_bengali_act} Section {target_section_id}", icon="✅")
            
            # Pass filters to search engine
            results = engine.search(search_query, top_k=30, re_rank_top_k=8, act_id=target_act_id, section_id=target_section_id)
            
            if not results:
                response_text = "I searched the Bangladeshi legal database but couldn't find relevant sections for your query. Please try rephrasing."
                message_placeholder.markdown(response_text)
                st.session_state.messages.append({"role": "assistant", "content": response_text})
            else:
                # 2. Build Context String
                context_str = ""
                
                for i, r in enumerate(results):
                    meta = r['metadata']
                    source_url = f"http://bdlaws.minlaw.gov.bd/act-{meta['act_id']}.html"
                    
                    context_str += f"Source {i+1}: {meta['act_title']} (Section {meta['section_id']})\n"
                    context_str += f"URL: {source_url}\n"
                    context_str += f"Content: {r['content']}\n\n"

                # INJECT GENERAL KNOWLEDGE (Metadata)
                act_stats = engine.get_act_info(corrected_prompt)
                metadata_context = ""
                if act_stats:
                    metadata_context = f"\nMetadata/Stats:\n{act_stats}\n(Use this ONLY for questions about total sections/numbers. For actual content, use the 'Context' below.)\n"

                # DEBUG PANEL
                with st.expander("🛠️ Developer Debug Info", expanded=False):
                    st.write(f"**Original Query:** {prompt}")
                    st.write(f"**Corrected Query:** {corrected_prompt}")
                    st.write(f"**Detected Acts:** {detected_acts}")
                    st.write(f"**Target Act ID:** {target_act_id}")
                    st.write(f"**Target Section ID:** {target_section_id}")
                    st.write(f"**Search Query passed to LLM:** {search_query}")
                    st.write(f"**Results Found:** {len(results)}")
                    if results:
                        st.write("**Top Result Metadata:**")
                        st.json(results[0]['metadata'])

                # 3. Generate Answer
                system_prompt = f"""You are UKIL.AI, an expert legal assistant for Bangladeshi Law. 
                Answer the user's question based PRIMARILY on the 'Context' provided below. 
                
                {metadata_context}
                
                Guidelines:
                - Be concise, professional, and empathetic.
                - Explain the law in simple terms.
                - **CITATION RULE**: You must cite your sources **at the end of the relevant paragraph**. 
                - **FORMAT**: Use markdown links for citations, e.g., [Penal Code, Section 302](http://...).
                - **URLS**: Use the exact URLs provided in the context for each source.
                - Do NOT list sources at the end. They must be woven into the text.
                - **DETAILED EXPLANATION**: If the user asks about a specific section, you MUST break down the explanation **bullet point by bullet point**. Explain every sub-section and clause in detail.
                - If the provided sections don't fully answer the question, state what is known and what is missing.
                - Do not hallucinate laws not present in the context.
                
                Context:
                {context_str}
                
                User Question: {prompt}
                (Note: System identified and searched for: '{search_query}')
                """
                
                bot_answer = ""
                # Retry logic for 429 errors
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        response = model.generate_content(system_prompt)
                        bot_answer = response.text
                        break
                    except Exception as e:
                        if "429" in str(e) or "Resource exhausted" in str(e):
                            if attempt < max_retries - 1:
                                time.sleep(2 ** attempt)
                                continue
                            else:
                                bot_answer = f"**System Error:** The AI service is currently overloaded. Please try again in a minute."
                        else:
                            bot_answer = f"Error generating answer: {e}"
                            break

                # 4. Display Result
                final_output = bot_answer
                message_placeholder.markdown(final_output)
                st.session_state.messages.append({"role": "assistant", "content": final_output})
