import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from collections import defaultdict
import json

# Page config
st.set_page_config(
    page_title="Interview Scheduling Optimizer", 
    layout="wide", 
    page_icon="📅",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        padding: 0rem 1rem;
        background: #f8fafc;
    }
    
    [data-testid="stMetricValue"] {
        font-size: 32px;
        font-weight: 700;
        color: #1e293b;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 14px;
        font-weight: 500;
        color: #64748b;
    }
    
    /* Hero Section */
    .hero-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 3rem 2rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 20px 60px rgba(102, 126, 234, 0.3);
    }
    
    .hero-card h1 {
        border: none;
        padding: 0;
        margin-bottom: 1rem;
        color: white;
    }
    
    /* Time Slot Cards */
    .time-slot-card {
        background: white;
        border: 2px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.25rem;
        margin: 0.75rem 0;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    .time-slot-card:hover {
        border-color: #667eea;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.15);
        transform: translateY(-2px);
    }
    
    .available-badge {
        background: linear-gradient(135deg, #10b981 0%, #34d399 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.875rem;
        display: inline-block;
        box-shadow: 0 4px 6px rgba(16, 185, 129, 0.2);
    }
    
    .conflict-badge {
        background: linear-gradient(135deg, #ef4444 0%, #f87171 100%);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.875rem;
        display: inline-block;
        box-shadow: 0 4px 6px rgba(239, 68, 68, 0.2);
    }
    
    /* Diversity Badges */
    .diversity-badge {
        display: inline-block;
        padding: 0.5rem 1.25rem;
        border-radius: 24px;
        font-size: 0.875rem;
        font-weight: 600;
        margin: 0.25rem 0.25rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .diversity-excellent {
        background: linear-gradient(135deg, #10b981 0%, #34d399 100%);
        color: white;
    }
    
    .diversity-good {
        background: linear-gradient(135deg, #3b82f6 0%, #60a5fa 100%);
        color: white;
    }
    
    .diversity-fair {
        background: linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%);
        color: white;
    }
    
    .diversity-poor {
        background: linear-gradient(135deg, #ef4444 0%, #f87171 100%);
        color: white;
    }
    
    /* Status Badge */
    .status-badge {
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.875rem;
        font-weight: 600;
        display: inline-block;
    }
    
    .status-scheduled {
        background: #dbeafe;
        color: #1e40af;
    }
    
    .status-completed {
        background: #d1fae5;
        color: #065f46;
    }
    
    .status-cancelled {
        background: #fee2e2;
        color: #991b1b;
    }
    
    /* Info Cards */
    .info-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        border-left: 4px solid #667eea;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        margin: 1rem 0;
    }
    
    .warning-card {
        background: #fffbeb;
        border-radius: 12px;
        padding: 1.5rem;
        border-left: 4px solid #f59e0b;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        margin: 1rem 0;
    }
    
    .success-card {
        background: #f0fdf4;
        border-radius: 12px;
        padding: 1.5rem;
        border-left: 4px solid #10b981;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        margin: 1rem 0;
    }
    
    /* Interview Panel Card */
    .panel-member {
        background: #f1f5f9;
        border-radius: 8px;
        padding: 0.75rem;
        margin: 0.5rem 0;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    
    .panel-avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-weight: 700;
        font-size: 1rem;
    }
    
    /* Progress bar */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
    }
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: #e2e8f0;
    }
    
    [data-testid="stSidebar"] .stRadio label {
        color: #e2e8f0;
    }
    
    /* Headers */
    h1 {
        color: #1e293b;
        font-weight: 700;
        padding-bottom: 1rem;
        border-bottom: 3px solid #667eea;
        margin-bottom: 2rem;
    }
    
    h2 {
        color: #334155;
        font-weight: 600;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    
    h3 {
        color: #475569;
        font-weight: 600;
        margin-top: 1.5rem;
        margin-bottom: 0.75rem;
    }
    
    /* Buttons */
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s;
        border: none;
    }
    
    .stButton>button[kind="primary"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        box-shadow: 0 4px 6px rgba(102, 126, 234, 0.3);
    }
    
    .stButton>button[kind="primary"]:hover {
        box-shadow: 0 6px 12px rgba(102, 126, 234, 0.4);
        transform: translateY(-1px);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background: transparent;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 12px 24px;
        border-radius: 8px 8px 0 0;
        font-weight: 600;
        background: white;
        border: 2px solid #e2e8f0;
        border-bottom: none;
    }
    
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-color: #667eea;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        font-weight: 600;
        border-radius: 8px;
        background: white;
        border: 1px solid #e2e8f0;
    }
    
    .streamlit-expanderHeader:hover {
        border-color: #667eea;
    }
    
    /* DataFrames */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Meeting Link */
    .meeting-link {
        background: #f1f5f9;
        padding: 0.75rem 1rem;
        border-radius: 8px;
        border-left: 3px solid #667eea;
        margin: 0.5rem 0;
        font-family: monospace;
    }
    
    /* Calendar Day Header */
    .calendar-day {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 12px;
        margin: 1.5rem 0 1rem 0;
        font-weight: 700;
        font-size: 1.25rem;
        box-shadow: 0 4px 6px rgba(102, 126, 234, 0.3);
    }
    
    /* Feedback Score */
    .score-indicator {
        display: inline-block;
        width: 40px;
        height: 40px;
        border-radius: 50%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 700;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'interviewers' not in st.session_state:
    st.session_state.interviewers = {}
if 'candidates' not in st.session_state:
    st.session_state.candidates = {}
if 'interviews' not in st.session_state:
    st.session_state.interviews = {}
if 'feedback' not in st.session_state:
    st.session_state.feedback = {}
if 'notifications' not in st.session_state:
    st.session_state.notifications = []

# Helper functions
def create_interviewer(name, email, department, role, gender, ethnicity, timezone="UTC", seniority="Mid-Level"):
    """Create interviewer profile"""
    return {
        'name': name,
        'email': email,
        'department': department,
        'role': role,
        'gender': gender,
        'ethnicity': ethnicity,
        'timezone': timezone,
        'seniority': seniority,
        'availability': {},
        'interviews_scheduled': [],
        'feedback_submitted': 0,
        'avg_feedback_time': 0,
        'created_at': datetime.now()
    }

def create_candidate(name, email, phone, position, level, source="LinkedIn"):
    """Create candidate profile"""
    return {
        'name': name,
        'email': email,
        'phone': phone,
        'position': position,
        'level': level,
        'source': source,
        'status': 'New',
        'stage': 'Initial Screen',
        'interviews': [],
        'resume_url': f"https://company.com/resumes/{name.replace(' ', '_').lower()}.pdf",
        'linkedin': f"https://linkedin.com/in/{name.replace(' ', '').lower()}",
        'created_at': datetime.now(),
        'last_contact': datetime.now(),
        'reminder_sent': False,
        'notes': []
    }

def create_interview(candidate_name, interview_type, date, time, duration, panel_members, location="Virtual"):
    """Create interview session"""
    interview_id = f"{candidate_name}_{interview_type}_{date}_{time}".replace(" ", "_").replace(":", "")
    return {
        'id': interview_id,
        'candidate': candidate_name,
        'type': interview_type,
        'date': date,
        'time': time,
        'duration': duration,
        'panel': panel_members,
        'location': location,
        'status': 'Scheduled',
        'created_at': datetime.now(),
        'created_by': 'Admin',
        'meeting_link': f"https://meet.company.com/{interview_id[:12]}",
        'calendar_event_id': f"cal_{interview_id[:8]}",
        'reminders_sent': [],
        'feedback_collected': [],
        'notes': '',
        'recording_url': None
    }

def check_conflicts(interviewer_name, date, start_time, duration):
    """Check if interviewer has conflicts"""
    conflicts = []
    end_time = (datetime.combine(date, start_time) + timedelta(minutes=duration)).time()
    
    for interview_id, interview in st.session_state.interviews.items():
        if interviewer_name in interview['panel'] and interview['status'] == 'Scheduled':
            if interview['date'] == date:
                interview_start = interview['time']
                interview_end = (datetime.combine(date, interview['time']) + 
                               timedelta(minutes=interview['duration'])).time()
                
                if not (end_time <= interview_start or start_time >= interview_end):
                    conflicts.append(interview)
    
    return conflicts

def calculate_diversity_score(panel_members):
    """Calculate diversity score for interview panel with detailed breakdown"""
    if not panel_members:
        return 0, "N/A", {}
    
    panel_data = [st.session_state.interviewers[name] for name in panel_members 
                  if name in st.session_state.interviewers]
    
    if not panel_data:
        return 0, "N/A", {}
    
    genders = set(p['gender'] for p in panel_data)
    ethnicities = set(p['ethnicity'] for p in panel_data)
    departments = set(p['department'] for p in panel_data)
    seniorities = set(p.get('seniority', 'Mid-Level') for p in panel_data)
    
    breakdown = {
        'gender_diversity': len(genders) > 1,
        'ethnic_diversity': len(ethnicities) > 1,
        'dept_diversity': len(departments) > 1,
        'seniority_diversity': len(seniorities) > 1,
        'panel_size': len(panel_data)
    }
    
    score = 0
    if breakdown['gender_diversity']:
        score += 30
    if breakdown['ethnic_diversity']:
        score += 30
    if breakdown['dept_diversity']:
        score += 20
    if breakdown['seniority_diversity']:
        score += 10
    if breakdown['panel_size'] >= 3:
        score += 10
    
    if score >= 80:
        rating = "Excellent"
    elif score >= 60:
        rating = "Good"
    elif score >= 40:
        rating = "Fair"
    else:
        rating = "Poor"
    
    return score, rating, breakdown

def find_available_slots(panel_members, date, duration=60, include_breaks=True):
    """Find common available time slots with lunch break consideration"""
    if not panel_members:
        return []
    
    work_start = datetime.strptime("09:00", "%H:%M").time()
    work_end = datetime.strptime("17:00", "%H:%M").time()
    lunch_start = datetime.strptime("12:00", "%H:%M").time()
    lunch_end = datetime.strptime("13:00", "%H:%M").time()
    
    available_slots = []
    current_time = datetime.combine(date, work_start)
    end_of_day = datetime.combine(date, work_end)
    
    while current_time + timedelta(minutes=duration) <= end_of_day:
        slot_time = current_time.time()
        slot_end_time = (current_time + timedelta(minutes=duration)).time()
        
        # Skip lunch hour
        if include_breaks and not (slot_end_time <= lunch_start or slot_time >= lunch_end):
            current_time += timedelta(minutes=30)
            continue
        
        is_available = True
        
        for member in panel_members:
            if member in st.session_state.interviewers:
                conflicts = check_conflicts(member, date, slot_time, duration)
                if conflicts:
                    is_available = False
                    break
        
        if is_available:
            available_slots.append(slot_time)
        
        current_time += timedelta(minutes=30)
    
    return available_slots

def send_reminder(interview_id):
    """Send reminders to all participants"""
    interview = st.session_state.interviews[interview_id]
    recipients = [interview['candidate']] + interview['panel']
    reminder = {
        'time': datetime.now(),
        'recipients': recipients,
        'type': 'Email + Calendar'
    }
    interview['reminders_sent'].append(reminder)
    
    # Add to notifications
    st.session_state.notifications.append({
        'time': datetime.now(),
        'message': f"Reminder sent for {interview['candidate']} - {interview['type']}",
        'type': 'reminder'
    })
    return True

def get_candidate_pipeline_stats():
    """Get statistics for candidate pipeline"""
    stages = defaultdict(int)
    for candidate in st.session_state.candidates.values():
        stages[candidate['stage']] += 1
    return stages

# Sidebar Navigation
with st.sidebar:
    st.markdown("<h2 style='color: white; text-align: center; margin-bottom: 2rem;'>📅 Interview Hub</h2>", unsafe_allow_html=True)
    
    page = st.radio("",
                    ["📊 Dashboard",
                     "👥 Interviewers", 
                     "🎯 Candidates",
                     "📅 Schedule Interview",
                     "🗓️ Calendar",
                     "🔔 Reminders",
                     "📝 Feedback",
                     "📈 Analytics"],
                    label_visibility="collapsed")
    
    st.markdown("---")
    
    # Quick Stats
    if st.session_state.interviews:
        st.markdown("<p style='color: #94a3b8; font-size: 0.875rem; font-weight: 600;'>QUICK STATS</p>", unsafe_allow_html=True)
        scheduled = sum(1 for i in st.session_state.interviews.values() if i['status'] == 'Scheduled')
        st.metric("This Week", scheduled, delta=None)
        
        pending_feedback = sum(1 for i in st.session_state.interviews.values() 
                              if i['status'] == 'Completed' and len(i['feedback_collected']) < len(i['panel']))
        if pending_feedback > 0:
            st.metric("Pending Feedback", pending_feedback, delta_color="inverse")
    
    st.markdown("---")
    st.caption("v2.0 Professional Edition")
    st.caption("© 2025 Interview Optimizer Pro")

# Main Content
if page == "📊 Dashboard":
    st.title("📊 Interview Dashboard")
    
    if not st.session_state.interviews and not st.session_state.candidates:
        st.markdown("""
        <div class="hero-card">
            <h1>Welcome to Interview Scheduling Optimizer</h1>
            <p style="font-size: 1.125rem; margin-bottom: 1.5rem; opacity: 0.95;">
                Transform your hiring process with intelligent scheduling, automated conflict resolution, 
                and diversity-focused panel creation.
            </p>
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 1rem; margin-top: 2rem;">
                <div style="background: rgba(255,255,255,0.15); padding: 1.5rem; border-radius: 12px;">
                    <h3 style="color: white; margin: 0 0 0.5rem 0;">🤖 Smart Scheduling</h3>
                    <p style="margin: 0; opacity: 0.9;">Auto-detect conflicts and suggest optimal time slots</p>
                </div>
                <div style="background: rgba(255,255,255,0.15); padding: 1.5rem; border-radius: 12px;">
                    <h3 style="color: white; margin: 0 0 0.5rem 0;">🌐 Diversity Tracking</h3>
                    <p style="margin: 0; opacity: 0.9;">Ensure balanced and inclusive interview panels</p>
                </div>
                <div style="background: rgba(255,255,255,0.15); padding: 1.5rem; border-radius: 12px;">
                    <h3 style="color: white; margin: 0 0 0.5rem 0;">🔔 Auto Reminders</h3>
                    <p style="margin: 0; opacity: 0.9;">Never miss an interview with automated notifications</p>
                </div>
                <div style="background: rgba(255,255,255,0.15); padding: 1.5rem; border-radius: 12px;">
                    <h3 style="color: white; margin: 0 0 0.5rem 0;">📊 Real-time Analytics</h3>
                    <p style="margin: 0; opacity: 0.9;">Track performance and optimize your hiring funnel</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info("👥 **Start by adding interviewers** to build your interview panel pool")
        with col2:
            st.info("🎯 **Add candidates** to track throughout the interview process")
        with col3:
            st.info("📅 **Schedule interviews** with automatic conflict detection")
    
    else:
        # KPI Metrics
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        
        total_interviews = len(st.session_state.interviews)
        scheduled = sum(1 for i in st.session_state.interviews.values() if i['status'] == 'Scheduled')
        completed = sum(1 for i in st.session_state.interviews.values() if i['status'] == 'Completed')
        candidates = len(st.session_state.candidates)
        interviewers = len(st.session_state.interviewers)
        
        avg_diversity = 0
        if st.session_state.interviews:
            diversity_scores = [calculate_diversity_score(i['panel'])[0] for i in st.session_state.interviews.values()]
            avg_diversity = sum(diversity_scores) / len(diversity_scores) if diversity_scores else 0
        
        col1.metric("Total Interviews", total_interviews, delta="+5 this week" if total_interviews > 0 else None)
        col2.metric("📅 Scheduled", scheduled)
        col3.metric("✅ Completed", completed)
        col4.metric("🎯 Candidates", candidates)
        col5.metric("👥 Interviewers", interviewers)
        col6.metric("🌐 Avg Diversity", f"{avg_diversity:.0f}%")
        
        st.markdown("---")
        
        # Main Dashboard Grid
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("### 📈 Interview Pipeline")
            
            # Pipeline stages
            pipeline_stages = ['Phone Screen', 'Technical', 'System Design', 'Behavioral', 'Cultural Fit', 'Final Round']
            stage_counts = defaultdict(int)
            
            for interview in st.session_state.interviews.values():
                stage_counts[interview['type']] += 1
            
            if stage_counts:
                fig = go.Figure(data=[
                    go.Funnel(
                        y=[s for s in pipeline_stages if s in stage_counts],
                        x=[stage_counts[s] for s in pipeline_stages if s in stage_counts],
                        textinfo="value+percent total",
                        marker=dict(
                            color=['#667eea', '#7c3aed', '#a855f7', '#c084fc', '#d8b4fe', '#e9d5ff']
                        )
                    )
                ])
                fig.update_layout(
                    height=400,
                    margin=dict(l=20, r=20, t=20, b=20)
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### 🎯 Interview Status")
            
            status_counts = defaultdict(int)
            for interview in st.session_state.interviews.values():
                status_counts[interview['status']] += 1
            
            if status_counts:
                fig = go.Figure(data=[go.Pie(
                    labels=list(status_counts.keys()),
                    values=list(status_counts.values()),
                    hole=.5,
                    marker_colors=['#60a5fa', '#34d399', '#fbbf24', '#f87171'],
                    textinfo='label+percent',
                    textposition='outside'
                )])
                fig.update_layout(
                    height=400,
                    margin=dict(l=20, r=20, t=20, b=20),
                    showlegend=False
                )
                st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Upcoming Interviews Section
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("### 📅 Upcoming Interviews")
            
            upcoming = [i for i in st.session_state.interviews.values() 
                       if i['status'] == 'Scheduled' and i['date'] >= datetime.now().date()]
            upcoming.sort(key=lambda x: (x['date'], x['time']))
            
            if upcoming[:5]:
                for interview in upcoming[:5]:
                    time_until = datetime.combine(interview['date'], interview['time']) - datetime.now()
                    hours_until = int(time_until.total_seconds() / 3600)
                    
                    score, rating, breakdown = calculate_diversity_score(interview['panel'])
                    
                    with st.container():
                        col_a, col_b, col_c = st.columns([3, 2, 1])
                        
                        with col_a:
                            st.markdown(f"**{interview['candidate']}** - {interview['type']}")
                            st.caption(f"🕐 {interview['date'].strftime('%b %d')} at {interview['time'].strftime('%I:%M %p')} ({interview['duration']} min)")
                        
                        with col_b:
                            if hours_until < 24:
                                st.markdown(f"<span class='available-badge'>⏰ in {hours_until}h</span>", unsafe_allow_html=True)
                            else:
                                days = hours_until // 24
                                st.caption(f"📅 in {days} days")
                            st.caption(f"👥 {len(interview['panel'])} interviewers")
                        
                        with col_c:
                            diversity_class = f"diversity-{rating.lower()}"
                            st.markdown(f"<span class='diversity-badge {diversity_class}'>{rating}</span>", unsafe_allow_html=True)
                        
                        st.divider()
            else:
                st.info("No upcoming interviews scheduled")
        
        with col2:
            st.markdown("### 🌐 Diversity Metrics")
            
            if st.session_state.interviews:
                ratings = [calculate_diversity_score(i['panel'])[1] for i in st.session_state.interviews.values()]
                rating_counts = defaultdict(int)
                for r in ratings:
                    rating_counts[r] += 1
                
                total = len(ratings)
                
                for rating in ['Excellent', 'Good', 'Fair', 'Poor']:
                    count = rating_counts.get(rating, 0)
                    pct = (count / total * 100) if total > 0 else 0
                    
                    if rating == 'Excellent':
                        st.success(f"✨ {rating}: {count} ({pct:.0f}%)")
                    elif rating == 'Good':
                        st.info(f"👍 {rating}: {count} ({pct:.0f}%)")
                    elif rating == 'Fair':
                        st.warning(f"⚠️ {rating}: {count} ({pct:.0f}%)")
                    else:
                        st.error(f"❌ {rating}: {count} ({pct:.0f}%)")
                
                st.markdown("---")
                
                # Diversity breakdown
                st.caption("**Diversity Factors:**")
                gender_div = sum(1 for i in st.session_state.interviews.values() 
                               if calculate_diversity_score(i['panel'])[2].get('gender_diversity'))
                ethnic_div = sum(1 for i in st.session_state.interviews.values() 
                               if calculate_diversity_score(i['panel'])[2].get('ethnic_diversity'))
                dept_div = sum(1 for i in st.session_state.interviews.values() 
                              if calculate_diversity_score(i['panel'])[2].get('dept_diversity'))
                
                st.write(f"🚻 Gender Diverse: {gender_div}/{total}")
                st.write(f"🌍 Ethnically Diverse: {ethnic_div}/{total}")
                st.write(f"🏢 Cross-Department: {dept_div}/{total}")

elif page == "👥 Interviewers":
    st.title("👥 Interviewer Management")
    
    tab1, tab2 = st.tabs(["➕ Add Interviewer", "📋 All Interviewers"])
    
    with tab1:
        st.markdown("### Add New Interviewer to Pool")
        
        with st.form("new_interviewer", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Full Name *", placeholder="John Doe")
                email = st.text_input("Email Address *", placeholder="john.doe@company.com")
                department = st.selectbox("Department *", 
                    ["Engineering", "Product", "Design", "Data Science", "DevOps",
                     "HR", "Marketing", "Sales", "Operations", "Finance", "Legal"])
                role = st.text_input("Job Title *", placeholder="Senior Software Engineer")
            
            with col2:
                seniority = st.selectbox("Seniority Level", 
                    ["Junior", "Mid-Level", "Senior", "Staff", "Principal", "Director", "VP", "C-Level"])
                gender = st.selectbox("Gender (for diversity tracking)", 
                    ["Male", "Female", "Non-binary", "Prefer not to say"])
                ethnicity = st.selectbox("Ethnicity (for diversity tracking)", 
                    ["Asian", "Black/African", "Hispanic/Latino", "White/Caucasian", 
                     "Middle Eastern", "Native American", "Pacific Islander", "Mixed", "Prefer not to say"])
                timezone = st.selectbox("Timezone", 
                    ["UTC", "EST (UTC-5)", "CST (UTC-6)", "MST (UTC-7)", "PST (UTC-8)", 
                     "GMT (UTC+0)", "CET (UTC+1)", "IST (UTC+5:30)"])
            
            st.info("ℹ️ Demographic data is used solely for ensuring diverse interview panels and is kept confidential.")
            
            submitted = st.form_submit_button("➕ Add Interviewer", use_container_width=True, type="primary")
            
            if submitted:
                if name and email and role:
                    if name not in st.session_state.interviewers:
                        st.session_state.interviewers[name] = create_interviewer(
                            name, email, department, role, gender, ethnicity, timezone, seniority
                        )
                        st.success(f"✅ Successfully added **{name}** to the interviewer pool!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("❌ An interviewer with this name already exists!")
                else:
                    st.error("❌ Please fill in all required fields (Name, Email, Title)!")
    
    with tab2:
        if st.session_state.interviewers:
            st.markdown("### Interviewer Pool Overview")
            
            # Summary stats
            col1, col2, col3, col4 = st.columns(4)
            total_interviewers = len(st.session_state.interviewers)
            total_interviews_conducted = sum(len(i['interviews_scheduled']) for i in st.session_state.interviewers.values())
            avg_per_interviewer = total_interviews_conducted / total_interviewers if total_interviewers > 0 else 0
            
            col1.metric("Total Interviewers", total_interviewers)
            col2.metric("Interviews Conducted", total_interviews_conducted)
            col3.metric("Avg per Interviewer", f"{avg_per_interviewer:.1f}")
            
            # Department breakdown
            dept_counts = defaultdict(int)
            for interviewer in st.session_state.interviewers.values():
                dept_counts[interviewer['department']] += 1
            col4.metric("Departments", len(dept_counts))
            
            st.markdown("---")
            
            # Create DataFrame
            interviewer_list = []
            for name, data in st.session_state.interviewers.items():
                interviewer_list.append({
                    'Name': name,
                    'Email': data['email'],
                    'Department': data['department'],
                    'Role': data['role'],
                    'Seniority': data.get('seniority', 'Mid-Level'),
                    'Interviews': len(data['interviews_scheduled']),
                    'Timezone': data['timezone']
                })
            
            df = pd.DataFrame(interviewer_list)
            st.dataframe(df, use_container_width=True, hide_index=True, height=400)
            
            st.markdown("---")
            
            # Detailed view with search
            search_term = st.text_input("🔍 Search interviewers", placeholder="Search by name, department, or role...")
            
            filtered_interviewers = {
                name: data for name, data in st.session_state.interviewers.items()
                if search_term.lower() in name.lower() or 
                   search_term.lower() in data['department'].lower() or
                   search_term.lower() in data['role'].lower()
            } if search_term else st.session_state.interviewers
            
            for name, data in filtered_interviewers.items():
                with st.expander(f"**{name}** - {data['role']} | {data['department']}"):
                    col1, col2, col3 = st.columns([2, 2, 1])
                    
                    with col1:
                        st.write(f"📧 **Email:** {data['email']}")
                        st.write(f"🏢 **Department:** {data['department']}")
                        st.write(f"👤 **Seniority:** {data.get('seniority', 'Mid-Level')}")
                        st.write(f"🌍 **Timezone:** {data['timezone']}")
                    
                    with col2:
                        st.write(f"📊 **Interviews Conducted:** {len(data['interviews_scheduled'])}")
                        st.write(f"💬 **Feedback Submitted:** {data.get('feedback_submitted', 0)}")
                        st.write(f"📅 **Joined:** {data['created_at'].strftime('%b %d, %Y')}")
                    
                    with col3:
                        if st.button("🗑️ Remove", key=f"remove_int_{name}", type="secondary"):
                            if len(data['interviews_scheduled']) > 0:
                                st.warning("Cannot remove interviewer with scheduled interviews")
                            else:
                                del st.session_state.interviewers[name]
                                st.success(f"Removed {name}")
                                st.rerun()
        else:
            st.info("👆 No interviewers added yet. Use the form above to build your interviewer pool.")

elif page == "🎯 Candidates":
    st.title("🎯 Candidate Management")
    
    tab1, tab2 = st.tabs(["➕ Add Candidate", "📋 All Candidates"])
    
    with tab1:
        st.markdown("### Add New Candidate")
        
        with st.form("new_candidate", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Full Name *", placeholder="Jane Smith")
                email = st.text_input("Email Address *", placeholder="jane.smith@email.com")
                phone = st.text_input("Phone Number", placeholder="+1 (555) 123-4567")
                position = st.text_input("Position Applied For *", placeholder="Senior Software Engineer")
            
            with col2:
                level = st.selectbox("Experience Level *", 
                    ["Entry Level", "Junior", "Mid-Level", "Senior", "Lead", "Principal", "Director", "Executive"])
                source = st.selectbox("Source", 
                    ["LinkedIn", "Indeed", "Glassdoor", "Referral", "Company Website", 
                     "Recruiter", "Job Fair", "Other"])
                stage = st.selectbox("Current Stage", 
                    ["Initial Screen", "Phone Screen", "Technical", "System Design", 
                     "Behavioral", "Cultural Fit", "Final Round", "Offer"])
            
            notes = st.text_area("Notes (optional)", placeholder="Any additional information about the candidate...")
            
            submitted = st.form_submit_button("➕ Add Candidate", use_container_width=True, type="primary")
            
            if submitted:
                if name and email and position:
                    if name not in st.session_state.candidates:
                        candidate = create_candidate(name, email, phone, position, level, source)
                        candidate['stage'] = stage
                        if notes:
                            candidate['notes'].append({
                                'time': datetime.now(),
                                'author': 'Admin',
                                'text': notes
                            })
                        st.session_state.candidates[name] = candidate
                        st.success(f"✅ Successfully added **{name}** to candidate pipeline!")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("❌ A candidate with this name already exists!")
                else:
                    st.error("❌ Please fill in all required fields (Name, Email, Position)!")
    
    with tab2:
        if st.session_state.candidates:
            st.markdown("### Candidate Pipeline")
            
            # Summary stats
            col1, col2, col3, col4 = st.columns(4)
            total_candidates = len(st.session_state.candidates)
            active_candidates = sum(1 for c in st.session_state.candidates.values() 
                                   if c['status'] in ['New', 'In Progress'])
            
            # Stage distribution
            stage_counts = get_candidate_pipeline_stats()
            
            col1.metric("Total Candidates", total_candidates)
            col2.metric("Active", active_candidates)
            col3.metric("Total Interviews", sum(len(c['interviews']) for c in st.session_state.candidates.values()))
            col4.metric("Pipeline Stages", len(stage_counts))
            
            st.markdown("---")
            
            # Pipeline visualization
            st.markdown("### 📊 Candidate Stage Distribution")
            
            if stage_counts:
                fig = go.Figure(data=[
                    go.Bar(
                        x=list(stage_counts.keys()),
                        y=list(stage_counts.values()),
                        marker_color='#667eea',
                        text=list(stage_counts.values()),
                        textposition='outside'
                    )
                ])
                fig.update_layout(
                    xaxis_title="Stage",
                    yaxis_title="Number of Candidates",
                    height=350,
                    margin=dict(l=20, r=20, t=20, b=20)
                )
                st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("---")
            
            # Filter and search
            col1, col2, col3 = st.columns(3)
            with col1:
                stage_filter = st.selectbox("Filter by Stage", 
                    ["All Stages"] + list(set(c['stage'] for c in st.session_state.candidates.values())))
            with col2:
                status_filter = st.selectbox("Filter by Status", 
                    ["All Statuses", "New", "In Progress", "Completed", "Rejected"])
            with col3:
                search_term = st.text_input("🔍 Search", placeholder="Search candidates...")
            
            # Filter candidates
            filtered_candidates = st.session_state.candidates.copy()
            
            if stage_filter != "All Stages":
                filtered_candidates = {k: v for k, v in filtered_candidates.items() if v['stage'] == stage_filter}
            
            if status_filter != "All Statuses":
                filtered_candidates = {k: v for k, v in filtered_candidates.items() if v['status'] == status_filter}
            
            if search_term:
                filtered_candidates = {
                    k: v for k, v in filtered_candidates.items()
                    if search_term.lower() in k.lower() or search_term.lower() in v['position'].lower()
                }
            
            # Display candidates
            st.markdown(f"### Showing {len(filtered_candidates)} candidates")
            
            for name, data in filtered_candidates.items():
                with st.expander(f"**{name}** - {data['position']} | {data['stage']}"):
                    col1, col2, col3 = st.columns([2, 2, 1])
                    
                    with col1:
                        st.write(f"📧 **Email:** {data['email']}")
                        st.write(f"📱 **Phone:** {data['phone']}")
                        st.write(f"💼 **Position:** {data['position']}")
                        st.write(f"📊 **Level:** {data['level']}")
                    
                    with col2:
                        st.write(f"🔄 **Stage:** {data['stage']}")
                        st.write(f"📍 **Status:** {data['status']}")
                        st.write(f"🔗 **Source:** {data['source']}")
                        st.write(f"📅 **Added:** {data['created_at'].strftime('%b %d, %Y')}")
                    
                    with col3:
                        st.write(f"**Interviews:** {len(data['interviews'])}")
                        if st.button("🗑️ Remove", key=f"remove_cand_{name}", type="secondary"):
                            if len(data['interviews']) > 0:
                                st.warning("Cannot remove candidate with scheduled interviews")
                            else:
                                del st.session_state.candidates[name]
                                st.success(f"Removed {name}")
                                st.rerun()
                    
                    if data['notes']:
                        st.markdown("**Notes:**")
                        for note in data['notes']:
                            st.caption(f"📝 {note['text']} - {note['author']} ({note['time'].strftime('%b %d, %Y')})")
        else:
            st.info("👆 No candidates added yet. Use the form above to add candidates to your pipeline.")

elif page == "📅 Schedule Interview":
    st.title("📅 Schedule Interview")
    
    if not st.session_state.candidates:
        st.warning("⚠️ Please add candidates first before scheduling interviews.")
    elif not st.session_state.interviewers:
        st.warning("⚠️ Please add interviewers first before scheduling interviews.")
    else:
        tab1, tab2 = st.tabs(["🤖 Smart Scheduler", "✍️ Manual Schedule"])
        
        with tab1:
            st.markdown("### AI-Powered Scheduling with Conflict Detection")
            st.caption("Let the system find the best available time slots for your interview panel")
            
            with st.form("auto_schedule"):
                col1, col2 = st.columns(2)
                
                with col1:
                    candidate = st.selectbox("Select Candidate *", list(st.session_state.candidates.keys()))
                    interview_type = st.selectbox("Interview Type *", 
                        ["Phone Screen", "Technical Interview", "System Design", "Behavioral Interview", 
                         "Cultural Fit", "Final Round", "Hiring Manager", "Executive Interview"])
                    date = st.date_input("Preferred Date *", min_value=datetime.now().date())
                
                with col2:
                    duration = st.selectbox("Duration *", 
                        [("30 min", 30), ("45 min", 45), ("60 min", 60), ("90 min", 90), ("2 hours", 120)],
                        format_func=lambda x: x[0])
                    location = st.selectbox("Location", ["Virtual (Zoom/Meet)", "Office - Conference Room A", 
                                                         "Office - Conference Room B", "Office - War Room", "Phone Call"])
                    include_lunch = st.checkbox("Avoid lunch hours (12-1 PM)", value=True)
                
                st.markdown("---")
                st.markdown("### 👥 Build Interview Panel")
                st.caption("Select interviewers to form a diverse and balanced panel")
                
                selected_panel = st.multiselect(
                    "Choose Panel Members *",
                    list(st.session_state.interviewers.keys()),
                    help="Aim for 2-4 interviewers with diverse backgrounds"
                )
                
                # Real-time diversity feedback
                if selected_panel:
                    score, rating, breakdown = calculate_diversity_score(selected_panel)
                    
                    col1, col2 = st.columns([1, 2])
                    with col1:
                        diversity_class = f"diversity-{rating.lower()}"
                        st.markdown(
                            f'<div style="text-align: center;"><span class="diversity-badge {diversity_class}">'
                            f'Diversity Score: {rating} ({score}/100)</span></div>',
                            unsafe_allow_html=True
                        )
                    
                    with col2:
                        indicators = []
                        if breakdown.get('gender_diversity'):
                            indicators.append("✅ Gender Diverse")
                        else:
                            indicators.append("❌ Not Gender Diverse")
                        
                        if breakdown.get('ethnic_diversity'):
                            indicators.append("✅ Ethnically Diverse")
                        else:
                            indicators.append("❌ Not Ethnically Diverse")
                        
                        if breakdown.get('dept_diversity'):
                            indicators.append("✅ Cross-Department")
                        else:
                            indicators.append("❌ Same Department")
                        
                        for indicator in indicators:
                            st.caption(indicator)
                
                submitted = st.form_submit_button("🔍 Find Available Time Slots", use_container_width=True, type="primary")
            
            # Handle form submission outside the form
            if submitted:
                if selected_panel:
                    st.session_state['search_params'] = {
                        'candidate': candidate,
                        'interview_type': interview_type,
                        'date': date,
                        'duration': duration[1],
                        'duration_label': duration[0],
                        'selected_panel': selected_panel,
                        'location': location
                    }
                    available_slots = find_available_slots(selected_panel, date, duration[1], include_lunch)
                    st.session_state['available_slots'] = available_slots
                else:
                    st.error("❌ Please select at least one interviewer for the panel!")
            
            # Display results outside form
            if 'available_slots' in st.session_state and 'search_params' in st.session_state:
                params = st.session_state['search_params']
                slots = st.session_state['available_slots']
                
                if slots:
                    st.markdown("---")
                    st.success(f"✅ Found **{len(slots)}** available time slots for {params['date'].strftime('%B %d, %Y')}")
                    
                    st.markdown("### 🕐 Available Time Slots")
                    
                    # Display slots in a grid
                    cols_per_row = 3
                    for i in range(0, min(len(slots), 12), cols_per_row):
                        cols = st.columns(cols_per_row)
                        for j, col in enumerate(cols):
                            if i + j < len(slots):
                                slot = slots[i + j]
                                end_time = (datetime.combine(params['date'], slot) + 
                                          timedelta(minutes=params['duration'])).time()
                                
                                with col:
                                    st.markdown(f"""
                                    <div class="time-slot-card">
                                        <div style="font-size: 1.25rem; font-weight: 700; color: #667eea; margin-bottom: 0.5rem;">
                                            🕐 {slot.strftime('%I:%M %p')}
                                        </div>
                                        <div style="color: #64748b; font-size: 0.875rem; margin-bottom: 1rem;">
                                            {end_time.strftime('%I:%M %p')} ({params['duration_label']})
                                        </div>
                                    </div>
                                    """, unsafe_allow_html=True)
                                    
                                    if st.button("📅 Book This Slot", key=f"book_{slot}", use_container_width=True, type="primary"):
                                        interview = create_interview(
                                            params['candidate'], params['interview_type'], params['date'], 
                                            slot, params['duration'], params['selected_panel'], params['location']
                                        )
                                        st.session_state.interviews[interview['id']] = interview
                                        st.session_state.candidates[params['candidate']]['interviews'].append(interview['id'])
                                        st.session_state.candidates[params['candidate']]['status'] = 'In Progress'
                                        
                                        for member in params['selected_panel']:
                                            st.session_state.interviewers[member]['interviews_scheduled'].append(interview['id'])
                                        
                                        del st.session_state['available_slots']
                                        del st.session_state['search_params']
                                        st.success(f"🎉 Interview scheduled successfully!")
                                        st.balloons()
                                        st.rerun()
                else:
                    st.markdown("---")
                    st.error("❌ No available time slots found for the selected date and panel.")
                    st.info("💡 **Suggestions:**\n- Try a different date\n- Reduce panel size\n- Check individual interviewer calendars for conflicts")
        
        with tab2:
            st.markdown("### Manual Interview Scheduling")
            st.caption("Schedule with custom time selection (conflicts will be flagged)")
            
            with st.form("manual_schedule"):
                col1, col2 = st.columns(2)
                
                with col1:
                    candidate = st.selectbox("Select Candidate *", list(st.session_state.candidates.keys()), key="m_cand")
                    interview_type = st.selectbox("Interview Type *", 
                        ["Phone Screen", "Technical Interview", "System Design", "Behavioral Interview", 
                         "Cultural Fit", "Final Round", "Hiring Manager", "Executive Interview"], key="m_type")
                    location = st.selectbox("Location", ["Virtual (Zoom/Meet)", "Office - Conference Room A", 
                                                         "Office - Conference Room B", "Office - War Room", "Phone Call"], key="m_loc")
                
                with col2:
                    date = st.date_input("Date *", min_value=datetime.now().date(), key="m_date")
                    time = st.time_input("Start Time *", value=datetime.now().replace(hour=10, minute=0).time(), key="m_time")
                    duration = st.selectbox("Duration *", 
                        [("30 min", 30), ("45 min", 45), ("60 min", 60), ("90 min", 90), ("2 hours", 120)],
                        format_func=lambda x: x[0], key="m_dur")
                
                selected_panel = st.multiselect(
                    "Select Interview Panel *",
                    list(st.session_state.interviewers.keys()),
                    key="m_panel"
                )
                
                # Check for conflicts in real-time
                conflicts_found = []
                if selected_panel:
                    for member in selected_panel:
                        conflicts = check_conflicts(member, date, time, duration[1])
                        if conflicts:
                            conflicts_found.append((member, conflicts))
                
                # Display conflicts
                if conflicts_found:
                    st.markdown("""
                    <div class="warning-card">
                        <h4 style="margin: 0 0 1rem 0;">⚠️ Scheduling Conflicts Detected</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    for member, conflicts in conflicts_found:
                        st.error(f"**{member}** has {len(conflicts)} conflict(s):")
                        for conflict in conflicts:
                            st.write(f"  • {conflict['type']} with {conflict['candidate']} at {conflict['time'].strftime('%I:%M %p')}")
                
                # Show diversity score
                if selected_panel:
                    score, rating, breakdown = calculate_diversity_score(selected_panel)
                    diversity_class = f"diversity-{rating.lower()}"
                    st.markdown(
                        f'<span class="diversity-badge {diversity_class}">Panel Diversity: {rating} ({score}/100)</span>',
                        unsafe_allow_html=True
                    )
                
                override = st.checkbox("⚠️ Override conflicts (not recommended)", value=False)
                
                submitted = st.form_submit_button("📅 Schedule Interview", use_container_width=True, type="primary")
                
                if submitted:
                    if selected_panel:
                        if conflicts_found and not override:
                            st.error("❌ Cannot schedule due to conflicts. Choose a different time or enable override.")
                        else:
                            interview = create_interview(
                                candidate, interview_type, date, time, duration[1], selected_panel, location
                            )
                            st.session_state.interviews[interview['id']] = interview
                            st.session_state.candidates[candidate]['interviews'].append(interview['id'])
                            st.session_state.candidates[candidate]['status'] = 'In Progress'
                            
                            for member in selected_panel:
                                st.session_state.interviewers[member]['interviews_scheduled'].append(interview['id'])
                            
                            st.success(f"🎉 Interview scheduled successfully!")
                            if conflicts_found:
                                st.warning("⚠️ Scheduled with conflicts - please notify affected interviewers")
                            st.balloons()
                            st.rerun()
                    else:
                        st.error("❌ Please select at least one interviewer for the panel!")

elif page == "🗓️ Calendar":
    st.title("🗓️ Interview Calendar")
    
    if not st.session_state.interviews:
        st.info("📅 No interviews scheduled yet. Go to 'Schedule Interview' to create your first interview.")
    else:
        # Date range selector
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            start_date = st.date_input("From", value=datetime.now().date())
        with col2:
            end_date = st.date_input("To", value=datetime.now().date() + timedelta(days=14))
        with col3:
            view_mode = st.selectbox("View", ["List View", "Day View"])
        
        st.markdown("---")
        
        # Filter interviews by date range
        filtered_interviews = [
            i for i in st.session_state.interviews.values()
            if start_date <= i['date'] <= end_date
        ]
        
        if filtered_interviews:
            # Summary
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Interviews", len(filtered_interviews))
            col2.metric("Unique Candidates", len(set(i['candidate'] for i in filtered_interviews)))
            col3.metric("Interviewers Involved", len(set(m for i in filtered_interviews for m in i['panel'])))
            
            st.markdown("---")
            
            # Group by date
            interviews_by_date = defaultdict(list)
            for interview in filtered_interviews:
                interviews_by_date[interview['date']].append(interview)
            
            # Display calendar
            for date in sorted(interviews_by_date.keys()):
                interviews = sorted(interviews_by_date[date], key=lambda x: x['time'])
                
                st.markdown(f"""
                <div class="calendar-day">
                    📅 {date.strftime('%A, %B %d, %Y')} ({len(interviews)} interviews)
                </div>
                """, unsafe_allow_html=True)
                
                for interview in interviews:
                    end_time = (datetime.combine(date, interview['time']) + 
                              timedelta(minutes=interview['duration'])).time()
                    
                    score, rating, breakdown = calculate_diversity_score(interview['panel'])
                    status_class = f"status-{interview['status'].lower().replace(' ', '-')}"
                    diversity_class = f"diversity-{rating.lower()}"
                    
                    with st.expander(
                        f"🕐 {interview['time'].strftime('%I:%M %p')} - {end_time.strftime('%I:%M %p')} | "
                        f"**{interview['candidate']}** - {interview['type']}"
                    ):
                        col1, col2 = st.columns([2, 1])
                        
                        with col1:
                            st.markdown(f"**Candidate:** {interview['candidate']}")
                            st.write(f"**Interview Type:** {interview['type']}")
                            st.write(f"**Duration:** {interview['duration']} minutes")
                            st.write(f"**Location:** {interview['location']}")
                            
                            st.markdown("**Panel Members:**")
                            for member in interview['panel']:
                                interviewer_data = st.session_state.interviewers.get(member, {})
                                st.markdown(f"""
                                <div class="panel-member">
                                    <div class="panel-avatar">{member[0]}</div>
                                    <div>
                                        <div style="font-weight: 600;">{member}</div>
                                        <div style="font-size: 0.875rem; color: #64748b;">
                                            {interviewer_data.get('role', 'N/A')} • {interviewer_data.get('department', 'N/A')}
                                        </div>
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)
                        
                        with col2:
                            score, rating, breakdown = calculate_diversity_score(interview['panel'])
                            st.metric("Diversity", rating, delta=f"{score}/100")
                            
                            if interview['status'] == 'Scheduled':
                                if st.button("✅ Mark Complete", key=f"complete_{interview['id']}"):
                                    st.session_state.interviews[interview['id']]['status'] = 'Completed'
                                    st.rerun()
                                if st.button("❌ Cancel", key=f"cancel_{interview['id']}"):
                                    st.session_state.interviews[interview['id']]['status'] = 'Cancelled'
                                    st.rerun()
                
                st.markdown("---")
        else:
            st.info("No interviews scheduled in the selected date range.")

elif page == "🔔 Reminders":
    st.title("🔔 Automated Reminders")
    
    if not st.session_state.interviews:
        st.info("📅 No interviews scheduled yet.")
    else:
        st.markdown("### Reminder Settings & Status")
        
        # Reminder statistics
        col1, col2, col3, col4 = st.columns(4)
        
        total_interviews = len([i for i in st.session_state.interviews.values() 
                               if i['status'] == 'Scheduled'])
        reminders_sent = len([i for i in st.session_state.interviews.values() 
                             if i['reminders_sent']])
        upcoming_24h = len([i for i in st.session_state.interviews.values() 
                           if i['status'] == 'Scheduled' and 
                           datetime.combine(i['date'], i['time']) <= datetime.now() + timedelta(hours=24)])
        
        col1.metric("Scheduled Interviews", total_interviews)
        col2.metric("Reminders Sent", reminders_sent)
        col3.metric("Upcoming (24h)", upcoming_24h)
        col4.metric("Pending Reminders", total_interviews - reminders_sent)
        
        st.markdown("---")
        
        # Reminder timeline
        tab1, tab2 = st.tabs(["⏰ Upcoming Reminders", "✅ Sent Reminders"])
        
        with tab1:
            st.markdown("### Interviews Requiring Reminders")
            
            upcoming_interviews = [
                i for i in st.session_state.interviews.values()
                if i['status'] == 'Scheduled' and i['date'] >= datetime.now().date()
            ]
            
            if upcoming_interviews:
                upcoming_interviews.sort(key=lambda x: (x['date'], x['time']))
                
                for interview in upcoming_interviews:
                    interview_dt = datetime.combine(interview['date'], interview['time'])
                    time_until = interview_dt - datetime.now()
                    hours_until = time_until.total_seconds() / 3600
                    
                    with st.container():
                        col1, col2, col3 = st.columns([3, 2, 1])
                        
                        with col1:
                            st.write(f"**{interview['candidate']}** - {interview['type']}")
                            st.caption(f"📅 {interview['date'].strftime('%b %d, %Y')} at {interview['time'].strftime('%I:%M %p')}")
                            st.caption(f"👥 Panel: {', '.join(interview['panel'][:2])}{'...' if len(interview['panel']) > 2 else ''}")
                        
                        with col2:
                            if hours_until < 24:
                                st.warning(f"⏰ In {int(hours_until)}h {int((hours_until % 1) * 60)}m")
                            else:
                                st.info(f"📅 In {int(hours_until / 24)} days")
                        
                        with col3:
                            if interview['reminders_sent']:
                                st.success("✅ Sent")
                            else:
                                if st.button("📧 Send", key=f"remind_{interview['id']}", type="primary"):
                                    send_reminder(interview['id'])
                                    st.success("Reminder sent!")
                                    st.rerun()
                        
                        st.divider()
            else:
                st.info("No upcoming interviews requiring reminders.")
        
        with tab2:
            st.markdown("### Reminder History")
            
            interviews_with_reminders = [
                i for i in st.session_state.interviews.values()
                if i['reminders_sent']
            ]
            
            if interviews_with_reminders:
                for interview in interviews_with_reminders:
                    with st.expander(f"**{interview['candidate']}** - {interview['type']} | {interview['date']}"):
                        for reminder in interview['reminders_sent']:
                            st.write(f"✅ Sent on {reminder['time'].strftime('%Y-%m-%d %H:%M')}")
                            st.write(f"📧 Recipients: {', '.join(reminder['recipients'])}")
                            st.divider()
            else:
                st.info("No reminders sent yet.")
        
        st.markdown("---")
        
        # Bulk reminder actions
        st.markdown("### 📨 Bulk Reminder Actions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📧 Send All Pending Reminders", type="primary", use_container_width=True):
                pending = [i for i in st.session_state.interviews.values() 
                          if i['status'] == 'Scheduled' and not i['reminders_sent']]
                for interview in pending:
                    send_reminder(interview['id'])
                st.success(f"✅ Sent reminders for {len(pending)} interviews!")
                st.rerun()
        
        with col2:
            if st.button("🔔 Send 24h Advance Reminders", use_container_width=True):
                upcoming = [i for i in st.session_state.interviews.values() 
                           if i['status'] == 'Scheduled' and 
                           datetime.combine(i['date'], i['time']) <= datetime.now() + timedelta(hours=24)]
                for interview in upcoming:
                    if not interview['reminders_sent']:
                        send_reminder(interview['id'])
                st.success(f"✅ Sent reminders for {len(upcoming)} upcoming interviews!")
                st.rerun()

elif page == "📝 Feedback":
    st.title("📝 Post-Interview Feedback Collection")
    
    if not st.session_state.interviews:
        st.info("📅 No interviews scheduled yet.")
    else:
        tab1, tab2, tab3 = st.tabs(["✍️ Submit Feedback", "📊 View Feedback", "📈 Analytics"])
        
        with tab1:
            st.markdown("### Submit Interview Feedback")
            
            # Filter completed interviews
            completed_interviews = [
                i for i in st.session_state.interviews.values()
                if i['status'] == 'Completed'
            ]
            
            if completed_interviews:
                with st.form("feedback_form"):
                    interview_options = {
                        f"{i['candidate']} - {i['type']} ({i['date']})": i['id']
                        for i in completed_interviews
                    }
                    
                    selected_interview = st.selectbox("Select Interview *", list(interview_options.keys()))
                    interview_id = interview_options[selected_interview]
                    interview = st.session_state.interviews[interview_id]
                    
                    interviewer_name = st.selectbox("Your Name (Interviewer) *", interview['panel'])
                    
                    st.markdown("---")
                    st.markdown("### Evaluation Criteria")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        technical_skills = st.slider("Technical Skills", 1, 5, 3,
                            help="Evaluate technical knowledge and expertise")
                        problem_solving = st.slider("Problem Solving", 1, 5, 3,
                            help="Ability to solve complex problems")
                        communication = st.slider("Communication", 1, 5, 3,
                            help="Clarity and effectiveness of communication")
                    
                    with col2:
                        cultural_fit = st.slider("Cultural Fit", 1, 5, 3,
                            help="Alignment with company values and culture")
                        experience = st.slider("Relevant Experience", 1, 5, 3,
                            help="Depth and relevance of experience")
                        enthusiasm = st.slider("Enthusiasm/Motivation", 1, 5, 3,
                            help="Passion and interest in the role")
                    
                    overall_recommendation = st.select_slider(
                        "Overall Recommendation",
                        options=["Strong No", "No", "Maybe", "Yes", "Strong Yes"],
                        value="Maybe"
                    )
                    
                    st.markdown("---")
                    st.markdown("### Detailed Feedback")
                    
                    strengths = st.text_area("Strengths", 
                        placeholder="What impressed you about this candidate?")
                    weaknesses = st.text_area("Areas for Improvement",
                        placeholder="What concerns or gaps did you identify?")
                    additional_comments = st.text_area("Additional Comments",
                        placeholder="Any other observations or notes?")
                    
                    submitted = st.form_submit_button("📤 Submit Feedback", 
                        use_container_width=True, type="primary")
                    
                    if submitted:
                        feedback_id = f"{interview_id}_{interviewer_name}_{datetime.now().timestamp()}"
                        
                        feedback = {
                            'id': feedback_id,
                            'interview_id': interview_id,
                            'interviewer': interviewer_name,
                            'candidate': interview['candidate'],
                            'interview_type': interview['type'],
                            'date_submitted': datetime.now(),
                            'scores': {
                                'technical_skills': technical_skills,
                                'problem_solving': problem_solving,
                                'communication': communication,
                                'cultural_fit': cultural_fit,
                                'experience': experience,
                                'enthusiasm': enthusiasm
                            },
                            'overall_recommendation': overall_recommendation,
                            'strengths': strengths,
                            'weaknesses': weaknesses,
                            'additional_comments': additional_comments
                        }
                        
                        st.session_state.feedback[feedback_id] = feedback
                        st.session_state.interviews[interview_id]['feedback_collected'].append(feedback_id)
                        
                        st.success(f"✅ Feedback submitted successfully by {interviewer_name}!")
                        st.balloons()
                        st.rerun()
            else:
                st.info("No completed interviews available for feedback submission.")
        
        with tab2:
            st.markdown("### Feedback Summary")
            
            if st.session_state.feedback:
                # Group feedback by candidate
                feedback_by_candidate = defaultdict(list)
                for feedback in st.session_state.feedback.values():
                    feedback_by_candidate[feedback['candidate']].append(feedback)
                
                for candidate, feedbacks in feedback_by_candidate.items():
                    with st.expander(f"**{candidate}** - {len(feedbacks)} feedback(s) received"):
                        # Calculate average scores
                        avg_scores = {
                            'technical_skills': 0,
                            'problem_solving': 0,
                            'communication': 0,
                            'cultural_fit': 0,
                            'experience': 0,
                            'enthusiasm': 0
                        }
                        
                        for feedback in feedbacks:
                            for key in avg_scores.keys():
                                avg_scores[key] += feedback['scores'][key]
                        
                        for key in avg_scores.keys():
                            avg_scores[key] /= len(feedbacks)
                        
                        # Display average scores
                        col1, col2, col3 = st.columns(3)
                        col1.metric("Technical", f"{avg_scores['technical_skills']:.1f}/5")
                        col2.metric("Communication", f"{avg_scores['communication']:.1f}/5")
                        col3.metric("Cultural Fit", f"{avg_scores['cultural_fit']:.1f}/5")
                        
                        # Show individual feedbacks
                        st.markdown("---")
                        for feedback in feedbacks:
                            st.markdown(f"**Feedback from {feedback['interviewer']}** - {feedback['interview_type']}")
                            st.write(f"📅 Submitted: {feedback['date_submitted'].strftime('%Y-%m-%d %H:%M')}")
                            st.write(f"**Recommendation:** {feedback['overall_recommendation']}")
                            
                            if feedback['strengths']:
                                st.success(f"💪 **Strengths:** {feedback['strengths']}")
                            if feedback['weaknesses']:
                                st.warning(f"⚠️ **Areas for Improvement:** {feedback['weaknesses']}")
                            if feedback['additional_comments']:
                                st.info(f"💬 **Comments:** {feedback['additional_comments']}")
                            
                            st.divider()
            else:
                st.info("No feedback submitted yet.")
        
        with tab3:
            st.markdown("### Feedback Analytics")
            
            if st.session_state.feedback:
                # Overall statistics
                col1, col2, col3, col4 = st.columns(4)
                
                total_feedback = len(st.session_state.feedback)
                unique_candidates = len(set(f['candidate'] for f in st.session_state.feedback.values()))
                avg_response_time = "< 24h"  # Simulated
                
                recommendations = [f['overall_recommendation'] for f in st.session_state.feedback.values()]
                strong_yes = recommendations.count('Strong Yes')
                
                col1.metric("Total Feedback", total_feedback)
                col2.metric("Candidates Reviewed", unique_candidates)
                col3.metric("Avg Response Time", avg_response_time)
                col4.metric("Strong Yes", strong_yes)
                
                st.markdown("---")
                
                # Charts
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("### 📊 Recommendation Distribution")
                    
                    rec_counts = defaultdict(int)
                    for rec in recommendations:
                        rec_counts[rec] += 1
                    
                    fig = go.Figure(data=[go.Pie(
                        labels=list(rec_counts.keys()),
                        values=list(rec_counts.values()),
                        hole=.4,
                        marker_colors=['#ef4444', '#f59e0b', '#fbbf24', '#34d399', '#10b981'],
                        textinfo='label+percent',
                        textposition='outside'
                    )])
                    fig.update_layout(height=300, margin=dict(l=20, r=20, t=20, b=20))
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.markdown("### 📈 Average Scores by Category")
                    
                    categories = ['Technical', 'Problem Solving', 'Communication', 
                                'Cultural Fit', 'Experience', 'Enthusiasm']
                    keys = ['technical_skills', 'problem_solving', 'communication',
                           'cultural_fit', 'experience', 'enthusiasm']
                    
                    avg_scores = []
                    for key in keys:
                        total = sum(f['scores'][key] for f in st.session_state.feedback.values())
                        avg_scores.append(total / len(st.session_state.feedback))
                    
                    fig = go.Figure(data=[
                        go.Bar(x=categories, y=avg_scores,
                              marker_color='#667eea',
                              text=[f"{s:.1f}" for s in avg_scores],
                              textposition='outside')
                    ])
                    fig.update_layout(
                        yaxis_title="Average Score",
                        yaxis_range=[0, 6],
                        height=300,
                        margin=dict(l=20, r=20, t=20, b=20)
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("---")
                
                # Top candidates
                st.markdown("### 🌟 Top Rated Candidates")
                
                candidate_avg_scores = {}
                for candidate in set(f['candidate'] for f in st.session_state.feedback.values()):
                    feedbacks = [f for f in st.session_state.feedback.values() if f['candidate'] == candidate]
                    total_score = 0
                    total_count = 0
                    for feedback in feedbacks:
                        for score in feedback['scores'].values():
                            total_score += score
                            total_count += 1
                    candidate_avg_scores[candidate] = total_score / total_count if total_count > 0 else 0
                
                top_candidates = sorted(candidate_avg_scores.items(), key=lambda x: x[1], reverse=True)[:5]
                
                for idx, (candidate, avg_score) in enumerate(top_candidates, 1):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.write(f"**{idx}. {candidate}**")
                    with col2:
                        st.metric("Score", f"{avg_score:.2f}/5")
            else:
                st.info("No feedback data available for analytics yet.")

elif page == "📈 Analytics":
    st.title("📈 Interview Analytics & Insights")
    
    if not st.session_state.interviews and not st.session_state.candidates:
        st.info("📊 No data available yet. Schedule some interviews to see analytics.")
    else:
        # Time-based metrics
        col1, col2, col3, col4 = st.columns(4)
        
        total_interviews = len(st.session_state.interviews)
        total_candidates = len(st.session_state.candidates)
        total_interviewers = len(st.session_state.interviewers)
        
        completed = sum(1 for i in st.session_state.interviews.values() if i['status'] == 'Completed')
        completion_rate = (completed / total_interviews * 100) if total_interviews > 0 else 0
        
        col1.metric("Total Interviews", total_interviews)
        col2.metric("Completion Rate", f"{completion_rate:.1f}%")
        col3.metric("Active Candidates", total_candidates)
        col4.metric("Interview Panel", total_interviewers)
        
        st.markdown("---")
        
        # Interview type distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📊 Interview Types")
            
            type_counts = defaultdict(int)
            for interview in st.session_state.interviews.values():
                type_counts[interview['type']] += 1
            
            if type_counts:
                fig = go.Figure(data=[go.Bar(
                    x=list(type_counts.keys()),
                    y=list(type_counts.values()),
                    marker_color='#667eea',
                    text=list(type_counts.values()),
                    textposition='outside'
                )])
                fig.update_layout(
                    xaxis_title="Interview Type",
                    yaxis_title="Count",
                    height=350,
                    margin=dict(l=20, r=20, t=20, b=20)
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### 🌐 Diversity Trends")
            
            if st.session_state.interviews:
                diversity_ratings = []
                for interview in st.session_state.interviews.values():
                    score, rating, breakdown = calculate_diversity_score(interview['panel'])
                    diversity_ratings.append(rating)
                
                rating_counts = defaultdict(int)
                for r in diversity_ratings:
                    rating_counts[r] += 1
                
                fig = go.Figure(data=[go.Pie(
                    labels=list(rating_counts.keys()),
                    values=list(rating_counts.values()),
                    hole=.4,
                    marker_colors=['#10b981', '#3b82f6', '#f59e0b', '#ef4444']
                )])
                fig.update_layout(
                    height=350,
                    margin=dict(l=20, r=20, t=20, b=20)
                )
                st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Interviewer workload
        st.markdown("### 👥 Interviewer Workload")
        
        interviewer_loads = {}
        for name, data in st.session_state.interviewers.items():
            interviewer_loads[name] = len(data['interviews_scheduled'])
        
        if interviewer_loads:
            sorted_loads = sorted(interviewer_loads.items(), key=lambda x: x[1], reverse=True)[:10]
            
            fig = go.Figure(data=[go.Bar(
                y=[name for name, _ in sorted_loads],
                x=[count for _, count in sorted_loads],
                orientation='h',
                marker_color='#764ba2',
                text=[count for _, count in sorted_loads],
                textposition='outside'
            )])
            fig.update_layout(
                xaxis_title="Number of Interviews",
                yaxis_title="Interviewer",
                height=400,
                margin=dict(l=20, r=20, t=20, b=20)
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Candidate pipeline
        st.markdown("### 🎯 Candidate Pipeline Status")
        
        stage_counts = get_candidate_pipeline_stats()
        
        if stage_counts:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Funnel chart
                stages_order = ['Initial Screen', 'Phone Screen', 'Technical', 'System Design', 
                               'Behavioral', 'Cultural Fit', 'Final Round', 'Offer']
                
                funnel_data = [(s, stage_counts.get(s, 0)) for s in stages_order if stage_counts.get(s, 0) > 0]
                
                if funnel_data:
                    fig = go.Figure(go.Funnel(
                        y=[s for s, _ in funnel_data],
                        x=[c for _, c in funnel_data],
                        textinfo="value+percent total",
                        marker=dict(color=['#667eea', '#7c3aed', '#a855f7', '#c084fc', '#d8b4fe', '#e9d5ff', '#f3e8ff', '#faf5ff'])
                    ))
                    fig.update_layout(height=400, margin=dict(l=20, r=20, t=20, b=20))
                    st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.markdown("#### Stage Breakdown")
                for stage, count in sorted(stage_counts.items(), key=lambda x: x[1], reverse=True):
                    st.metric(stage, count)

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.caption("📅 Interview Scheduling Optimizer")
with col2:
    st.caption("v2.0 Professional Edition")
with col3:
    st.caption("© 2025 All Rights Reserved")