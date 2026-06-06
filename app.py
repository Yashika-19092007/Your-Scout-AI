import streamlit as st
import requests
from bs4 import BeautifulSoup
import ollama

def scrape_website(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            # Scrape up to 4000 characters so local Ollama stays fast
            return soup.get_text(separator=' ', strip=True)[:4000] 
        else:
            return f"Error: Status Code {response.status_code}"
    except Exception as e:
        return f"Error: {str(e)}"

def run_scout_agent(web_text, user_goal):
    # This prompt makes the AI act as a flexible agent for ANY goal
    prompt = f"""
    You are 'Your Scout AI', an autonomous web intelligence agent.
    Your objective is: {user_goal}
    
    Analyze the following scraped text from a webpage and fulfill the objective completely.
    
    Provide your intelligence report in clean markdown using these pointers:
    - **Target Information Found**: Extract exactly what the user asked for.
    - **Context & Insights**: What else should the user know about this data?
    - **Recommended Next Steps**: What action should the user take based on this?
    
    If the text does not contain relevant data to achieve the objective, explain what is missing.
    
    Webpage Data:
    {web_text}
    """
    
    try:
        response = ollama.generate(model='llama3', prompt=prompt)
        return response['response']
    except Exception as e:
        return f"Error connecting to local Ollama: {e}"

# --- Streamlit Dashboard UI ---
st.set_page_config(page_title="Your Scout AI", layout="wide")
st.title("🚀 Your Scout AI")
st.write("An autonomous Agentic Web assistant. Paste any link, tell it your goal, and let the local AI scan it for you.")

# Main input controls
url_to_scan = st.text_input("Enter any URL to Scout:", placeholder="https://example.com/news")
goal_to_achieve = st.text_input("What is your goal? (What should the agent find?):", placeholder="e.g., Find the pricing plans, check for upcoming deadlines, extract contact info")

if st.button("Deploy Scout Agent"):
    if not url_to_scan or not goal_to_achieve:
        st.warning("Please fill in both the URL and your goal!")
    else:
        with st.spinner("Scouting the web domain..."):
            raw_data = scrape_website(url_to_scan)
            
        if "Error" in raw_data:
            st.error(raw_data)
        else:
            st.success("Web data retrieved successfully! Activating Ollama Brain...")
            
            with st.spinner("Agent is reasoning through the data..."):
                report = run_scout_agent(raw_data, goal_to_achieve)
                
            st.subheader(" Agent Intelligence Report")
            st.markdown(report)
            
            with st.expander("View Raw Source Text"):
                st.write(raw_data)
