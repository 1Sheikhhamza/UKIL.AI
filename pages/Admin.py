import streamlit as st
import os
from dotenv import load_dotenv
from admin_utils import AdminUtils
import pandas as pd

load_dotenv()

st.set_page_config(page_title="Admin Panel - UKIL.AI", page_icon="🔧", layout="wide")

st.title("🔧 UKIL.AI Admin Panel")

# Authentication
def check_password():
    """Returns `True` if the user had a correct password."""
    def password_entered():
        """Checks whether a password entered by the user is correct."""
        if st.session_state["password"] == os.getenv("ADMIN_PASSWORD", "admin123"):
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # don't store password
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        # First run, show input for password.
        st.text_input(
            "Password", type="password", on_change=password_entered, key="password"
        )
        st.info("💡 Default password: Use ADMIN_PASSWORD from .env file")
        return False
    elif not st.session_state["password_correct"]:
        # Password not correct, show input + error.
        st.text_input(
            "Password", type="password", on_change=password_entered, key="password"
        )
        st.error("😕 Password incorrect")
        return False
    else:
        # Password correct.
        return True

if not check_password():
    st.stop()

# Initialize admin utils
admin = AdminUtils()

# Create tabs
tab1, tab2, tab3 = st.tabs(["📊 Database Verification", "📤 Upload New Acts", "⚙️ Database Management"])

with tab1:
    st.header("Database Verification")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        search_query = st.text_input("Search by Act ID, Title, or Section", placeholder="e.g., 305 or Muslim Family")
    
    with col2:
        if st.button("🔍 Search", use_container_width=True):
            if search_query:
                with st.spinner("Searching..."):
                    results = admin.search_act(search_query)
                    st.session_state['search_results'] = results
    
    # Display results
    if 'search_results' in st.session_state and st.session_state['search_results']:
        st.success(f"Found {len(st.session_state['search_results'])} results")
        
        for result in st.session_state['search_results']:
            with st.expander(f"📄 {result['act_title']} - Section {result['section_id']}"):
                st.markdown(f"**Act ID:** {result['act_id']}")
                st.markdown(f"**Section Title:** {result['section_title']}")
                st.markdown(f"**Content Preview:**")
                st.text(result['content'])
    
    st.divider()
    
    # Get all sections of a specific act
    st.subheader("View All Sections of an Act")
    act_id_input = st.text_input("Enter Act ID", placeholder="e.g., 305")
    if st.button("Get All Sections"):
        if act_id_input:
            with st.spinner("Retrieving sections..."):
                sections = admin.get_act_sections(act_id_input)
                if sections:
                    st.success(f"Found {len(sections)} sections")
                    for sec in sections:
                        with st.expander(f"Section {sec['section_id']} - {sec['section_title']}"):
                            st.markdown(sec['content'])
                else:
                    st.warning("No sections found for this Act ID")

with tab2:
    st.header("Upload New Legal Acts")
    
    st.markdown("""
    Upload HTML files downloaded from [bdlaws.minlaw.gov.bd](http://bdlaws.minlaw.gov.bd) in the print format.
    The parser will automatically extract sections and add them to the database.
    """)
    
    uploaded_file = st.file_uploader("Choose HTML file", type=['html', 'htm'])
    
    if uploaded_file is not None:
        # Preview
        file_content = uploaded_file.read().decode('utf-8')
        
        st.subheader("Preview & Parse")
        
        if st.button("🔍 Parse File"):
            with st.spinner("Parsing..."):
                try:
                    chunks = admin.parse_uploaded_file(file_content, uploaded_file.name)
                    st.session_state['parsed_chunks'] = chunks
                    
                    st.success(f"✅ Successfully parsed {len(chunks)} sections")
                    
                    # Show preview
                    if chunks:
                        st.markdown(f"**Act Title:** {chunks[0]['act_title']}")
                        st.markdown(f"**Act ID:** {chunks[0]['act_id']}")
                        st.markdown(f"**Total Sections:** {len(chunks)}")
                        
                        with st.expander("Preview First 3 Sections"):
                            for chunk in chunks[:3]:
                                st.markdown(f"**Section {chunk['section_id']}:** {chunk['section_title']}")
                                st.text(chunk['content'][:200] + "...")
                                st.divider()
                        
                except Exception as e:
                    st.error(f"❌ Parse Error: {str(e)}")
        
        # Ingest button
        if 'parsed_chunks' in st.session_state and st.session_state['parsed_chunks']:
            st.divider()
            st.warning("⚠️ This will add the sections to ChromaDB. Duplicate sections will be updated.")
            
            if st.button("✅ Ingest into Database", type="primary"):
                with st.spinner("Ingesting..."):
                    result = admin.ingest_documents(st.session_state['parsed_chunks'])
                    
                    if result['status'] == 'SUCCESS':
                        st.success(f"✅ Successfully ingested {result['count']} sections!")
                        del st.session_state['parsed_chunks']
                        st.balloons()
                    else:
                        st.error(f"❌ Ingestion Error: {result['message']}")

with tab3:
    st.header("Database Management")
    
    # Stats
    st.subheader("📊 Database Statistics")
    if st.button("Refresh Stats"):
        stats = admin.get_db_stats()
        if stats['status'] == 'OK':
            col1, col2 = st.columns(2)
            col1.metric("Total Sections", stats['total_sections'])
            col2.metric("Total Acts", stats['total_acts'])
        else:
            st.error(f"Error: {stats.get('message', 'Unknown error')}")
    
    st.divider()
    
    # Cache management
    st.subheader("🔄 Cache Management")
    st.info("If you've updated the database, clear the Streamlit cache to force the RAG engine to reload.")
    
    if st.button("Clear All Caches", type="secondary"):
        st.cache_resource.clear()
        st.success("✅ All caches cleared! The RAG engine will reload on the next query.")
    
    st.divider()
    
    # Danger zone
    st.subheader("⚠️ Danger Zone")
    with st.expander("🗑️ Rebuild Entire Database", expanded=False):
        st.error("**WARNING**: This will delete all documents and re-run the full ingestion. This cannot be undone!")
        confirm = st.text_input("Type 'REBUILD' to confirm", key="rebuild_confirm")
        
        if st.button("Rebuild Database", type="primary", disabled=(confirm != "REBUILD")):
            st.warning("This feature requires running ingest_db.py manually for now.")
            st.code("python3 ingest_db.py", language="bash")

# Footer
st.divider()
st.caption("🔒 Admin Panel | UKIL.AI Database Management")
st.caption("Main Application: [Go to Search](http://localhost:8501)")
