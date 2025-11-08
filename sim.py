import streamlit as st
import time
import random  # Import the random module

# --- Game Scenarios ---
# This dictionary holds the entire game's logic.
# Each key is a unique ID for a game state.
# 'text': The story/scenario presented to the player.
# 'choices': A list of decisions the player can make.
# 'effect': The impact of that choice on the game's metrics (budget, security, production).
# 'next_id': The ID of the scenario that comes next after this choice.
SCENARIOS = {
    'start': {
        'text': """
        Welcome to your new role as Chief Information Security Officer (CISO) at **AquaVita Bottling**. 
        
        The CEO has green-lit **"Project Nexus"**, a massive $1,000,000 initiative to create a "smart factory" by connecting all our machines to a new IIoT platform. 
        
        Your job is to manage the cybersecurity risk of this project *without* delaying the launch. You have a **$500,000 security budget** to work with. Good luck.
        """,
        'choices': [
            {'text': "I'm ready to secure this factory.", 'next_id': 'scenario_1', 'effect': {'budget': 0, 'security': 0, 'production': 0}}
        ]
    },
    'scenario_1': {
        'text': """
        **Day 1:** The OT (Operational Technology) team is ready to connect the main bottling line. 
        
        However, the HMI (Human-Machine Interface) on this line is **running on an unpatched Windows XP machine**. The vendor says a modern replacement will cost $100,000 and take 3 weeks. 
        
        The Plant Manager (Raj) says, "We can't wait. We need the data now!"
        """,
        'choices': [
            {
                'text': "Connect it. We need to show progress. Accept the risk.",
                'next_id': 'scenario_2',
                'effect': {'budget': 0, 'security': -20, 'production': 5, 'log': "High risk accepted. Unpatched XP system is now on the network.", 'ceo_confidence': 5}
            },
            {
                'text': "Deny the connection. Pay $100,000 to upgrade the HMI.",
                'next_id': 'scenario_2',
                'effect': {'budget': -100000, 'security': 15, 'production': -5, 'log': "Production delayed, but a major vulnerability was eliminated.", 'ceo_confidence': -15}
            },
            {
                'text': "Buy a $15,000 segmentation firewall to put *between* the XP machine and the network.",
                'next_id': 'scenario_2',
                'effect': {'budget': -15000, 'security': 10, 'production': 0, 'log': "Good compromise. The HMI is 'air-gapped' by a firewall.", 'ceo_confidence': 0}
            }
        ]
    },
    'scenario_2': {
        'text': """
        **Day 20:** The new IIoT vendor has just installed **500 new "smart" sensors** on the mixing vats. 
        
        A security intern discovers they are all using the **default password `admin/1234`**. The vendor's manual "recommends" changing them, but it's a manual process for each sensor.
        """,
        'choices': [
            {
                'text': "It's fine. They are *inside* our network. No one will find them.",
                'next_id': 'scenario_3',
                'effect': {'budget': 0, 'security': -30, 'production': 0, 'log': "Massive vulnerability. 500 open doors are now on the network.", 'ceo_confidence': 0}
            },
            {
                'text': "Pay $25,000 in overtime to have a team manually change every password.",
                'next_id': 'scenario_3',
                'effect': {'budget': -25000, 'security': 20, 'production': -2, 'log': "Passwords hardened. A tedious but critical fix.", 'ceo_confidence': -5}
            },
            {
                'text': "Tell the vendor they won't get their final payment until *they* fix it.",
                'next_id': 'scenario_3',
                'effect': {'budget': 0, 'security': 5, 'production': -5, 'log': "Vendor is furious. Project timeline is slipping.", 'ceo_confidence': -10}
            }
        ]
    },
    'scenario_3': {
        'text': """
        **Day 45:** The IT department wants to give the cloud vendor **remote access** to the IIoT network for "easier maintenance and AI updates." 
        
        This would mean opening a port from the internet directly to the factory floor.
        """,
        'choices': [
            {
                'text': "Approve it. The vendor is a partner. We need the AI updates.",
                'next_id': 'check_phishing_event',
                'effect': {'budget': 0, 'security': -25, 'production': 5, 'log': "A direct port from the internet to the factory is open.", 'ceo_confidence': 5}
            },
            {
                'text': "Approve, but spend $50,000 on a secure VPN & Multi-Factor Authentication (MFA).",
                'next_id': 'check_phishing_event',
                'effect': {'budget': -50000, 'security': 10, 'production': 2, 'log': "Secure remote access established. Expensive but safe.", 'ceo_confidence': 0}
            }
        ]
    },

    # --- EVENT SCENARIOS ---
    'check_phishing_event': {
        'text': "Time to check the logs...",
        'choices': [
            {'text': "Continue...", 'next_id': 'event_phishing', 'effect': {'budget': 0, 'security': 0, 'production': 0}}
        ]
    },
    'event_phishing': {
        'text': """
        **Day 60: A PHISHING ATTACK!**
        
        An email from "IT Support" with a malicious link was opened by an accountant. The attacker is now inside the **IT (Corporate) Network**. 
        
        They are scanning for a way to the **OT (Factory) Network**...
        """,
        'choices': [
            {'text': "Oh no...", 'next_id': 'resolve_phishing', 'effect': {'budget': 0, 'security': 0, 'production': 0}}
        ]
    },
    'resolve_phishing': {
        'text': "Checking impact...",
        'choices': [
            {'text': "...", 'next_id': 'final_scenario', 'effect': {'budget': 0, 'security': 0, 'production': 0}}
        ]
    },

    # --- ENDING SCENARIOS ---
    'game_over_ransomware': {
        'text': """
        **GAME OVER: CATASTROPHE**
        
        The attacker pivoted from the IT network to the OT network. 
        
        Your **low security** (likely from the unpatched XP machine or default passwords) gave them a clear path. 
        
        A **LockerGoga** ransomware variant has encrypted all HMIs and PLCs. The factory is silent. **Production is 0.** The CEO wants your badge.
        """,
        'choices': [
            {'text': "Restart Game", 'next_id': 'start', 'effect': {'budget': 0, 'security': 0, 'production': 0}}
        ]
    },
    'game_over_budget': {
        'text': """
        **GAME OVER: FIRED**
        
        You've spent your entire **$500,000 budget** and the project isn't even live. 
        
        While the factory is secure, the CFO has fired you for "gross financial mismanagement." 
        
        Security must also be business-efficient.
        """,
        'choices': [
            {'text': "Restart Game", 'next_id': 'start', 'effect': {'budget': 0, 'security': 0, 'production': 0}}
        ]
    },
    'game_over_confidence': {
        'text': """
        **GAME OVER: VOTE OF NO CONFIDENCE**
        
        The CEO is tired of your constant project delays and budget overruns. 
        
        While you were focused on security, you lost the trust of the management team.
        
        You've been fired for "not being a team player."
        """,
        'choices': [
            {'text': "Restart Game", 'next_id': 'start', 'effect': {'budget': 0, 'security': 0, 'production': 0}}
        ]
    },
    'game_won': {
        'text': """
        **PROJECT LAUNCHED!**
        
        The phishing attack was **CONTAINED**!
        
        The attacker's probe was stopped by your security measures. The board is thrilled.
        
        Let's review your final performance score...
        """,
        'choices': [
            {'text': "Play Again", 'next_id': 'start', 'effect': {'budget': 0, 'security': 0, 'production': 0}}
        ]
    }
}

# --- Game Functions ---

def initialize_game():
    """Sets or resets the game state in Streamlit's session."""
    st.session_state.budget = 500000
    st.session_state.security = 40  # Start with a lower baseline to make it harder
    st.session_state.production = 50 # Start with a baseline
    st.session_state.ceo_confidence = 70 # Start with the CEO being skeptical
    st.session_state.current_scenario_id = 'start'
    st.session_state.log_messages = ["--- Game Log Initialized ---"]

def handle_choice(choice):
    """
    This function is called when a player clicks a choice button.
    It updates the game state based on the choice's effects.
    """
    effect = choice['effect']
    
    # Update metrics
    st.session_state.budget += effect.get('budget', 0)
    st.session_state.security += effect.get('security', 0)
    st.session_state.production += effect.get('production', 0)
    st.session_state.ceo_confidence += effect.get('ceo_confidence', 0)
    
    # Add a log message
    if 'log' in effect:
        st.session_state.log_messages.append(effect['log'])
    
    # Check for game-ending conditions
    if st.session_state.budget < 0:
        st.session_state.current_scenario_id = 'game_over_budget'
    elif st.session_state.ceo_confidence < 30:
        st.session_state.current_scenario_id = 'game_over_confidence'
    elif choice['next_id'] == 'resolve_phishing':
        # This is the key logic check after the phishing event
        attack_strength = random.randint(40, 70) # The attack's "roll"
        defense_strength = st.session_state.security
        st.session_state.log_messages.append(f"Phishing Event: Attack Strength: {attack_strength} vs. Your Security: {defense_strength}")

        if defense_strength < attack_strength:
            st.session_state.current_scenario_id = 'game_over_ransomware'
            st.session_state.production = 0
        else:
            st.session_state.current_scenario_id = 'game_won'
    elif choice['next_id'] == 'start':
        # Reset the game
        initialize_game()
    else:
        # Move to the next scenario
        st.session_state.current_scenario_id = choice['next_id']

# --- Main Application ---
st.set_page_config(page_title="Project Nexus: CISO Challenge", layout="wide")

# Initialize game state if it's not already set
if 'budget' not in st.session_state:
    initialize_game()

# --- Header ---
st.title("Project Nexus: The CISO Challenge 🛡️")
st.markdown("A Cybersecurity Game for Management Students")

# --- Sidebar (Dashboard) ---
with st.sidebar:
    st.header("CISO Dashboard")
    
    # Format metrics
    budget_color = "normal" if st.session_state.budget > 100000 else "inverse"
    security_color = "normal" if st.session_state.security >= 50 else "inverse"
    production_color = "normal" if st.session_state.production >= 50 else "inverse"
    
    st.metric(label="Security Budget", value=f"${st.session_state.budget:,.0f}", delta_color=budget_color)
    st.metric(label="Security Score", value=f"{st.session_state.security} / 100", delta_color=security_color)
    st.metric(label="Production Efficiency", value=f"{st.session_state.production}%", delta_color=production_color)
    
    ceo_color = "normal" if st.session_state.ceo_confidence >= 50 else "inverse"
    st.metric(label="CEO Confidence", value=f"{st.session_state.ceo_confidence} / 100", delta_color=ceo_color)
    
    st.divider()
    st.button("Restart Game", on_click=initialize_game, use_container_width=True)


# --- Main Game Area ---
main_container = st.container()
scenario = SCENARIOS[st.session_state.current_scenario_id]

# Display scenario text
main_container.markdown(scenario['text'])

# Display final score
if st.session_state.current_scenario_id == 'game_won':
    st.balloons()
    final_score = (st.session_state.budget) + (st.session_state.security * 1000) + (st.session_state.production * 500) + (st.session_state.ceo_confidence * 200)
    
    st.subheader("Final CISO Score")
    st.metric(label="Total Score", value=f"{final_score:,.0f}")
    
    st.markdown(f"""
    **Score Breakdown:**
    - **Budget Bonus:** ${st.session_state.budget:,.0f}
    - **Security Bonus:** {st.session_state.security} x 1,000 = {st.session_state.security * 1000:,.0f}
    - **Production Bonus:** {st.session_state.production} x 500 = {st.session_state.production * 500:,.0f}
    - **Confidence Bonus:** {st.session_state.ceo_confidence} x 200 = {st.session_state.ceo_confidence * 200:,.0f}
    """)

main_container.divider()

# Display choices
cols = st.columns(len(scenario['choices']))
for i, choice in enumerate(scenario['choices']):
    cols[i].button(
        choice['text'], 
        on_click=handle_choice, 
        args=(choice,), 
        key=f"choice_{i}", 
        use_container_width=True
    )
