import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime

def render(mrs, clients, attendance, visits, role, region):
    
    title_suffix = f"- {region} Region" if role == "Regional Admin" else "- All Regions (Pune HQ)"
    st.title(f"Dashboard Overview {title_suffix}")
    
    # Today's metrics
    today = attendance['Date'].max() # Use max date from mock data as 'today'
    
    # Check-ins today
    today_attendance = attendance[attendance['Date'] == today]
    checkins_today = today_attendance['MR_ID'].nunique()
    total_mrs = len(mrs)
    
    st.markdown("### Today's Snapshot")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info(f"📅 **Date:** {today.strftime('%d %b %Y')}")
    
    with col2:
        st.metric("MR Attendance (Check-ins)", f"{checkins_today} / {total_mrs}", 
                  delta=f"{round(checkins_today/total_mrs*100)}%" if total_mrs>0 else "0%")
    
    today_visits = visits[visits['Date'] == today]
    with col3:
        st.metric("Total Client Visits Today", f"{len(today_visits)}")
    
    st.markdown("---")
    st.header("Visit Analytics")
    
    # Group by date to show trends (convert column to string for plotly categorical, or let plotly handle date)
    visits_by_date = visits.groupby('Date').size().reset_index(name='Visit Count')
    
    if not visits_by_date.empty:
        fig = px.area(visits_by_date, x='Date', y='Visit Count', 
                      title='Client Visits Over Last 30 Days',
                      color_discrete_sequence=["#483bff"],
                          template="plotly_white")
            
        fig.update_layout(xaxis_title="Date", yaxis_title="Number of Visits", hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True, theme=None)
    else:
        st.warning("No visit data available for trend graph.")
    
    # Performance Graph: MRs by visit count
    if role != "MR":
        st.markdown("---")
        st.subheader("MR Performance (Total Visits)")
        
        if not visits.empty:
            mr_visit_counts = visits.groupby('MR_ID').size().reset_index(name='Total Visits')
            # Merge with MR names
            mr_visit_counts = pd.merge(mr_visit_counts, mrs[['MR_ID', 'Name', 'Region']], on='MR_ID')
            
            # Sort values
            mr_visit_counts = mr_visit_counts.sort_values(by='Total Visits', ascending=True) # Ascending for horizontal bar
        
            fig_bar = px.bar(mr_visit_counts, 
                             x='Total Visits', y='Name', 
                             color='Region' if role == 'Head-Admin' else None,
                             orientation='h',
                             title='Total Visits per Medical Representative',
                             color_discrete_sequence=px.colors.qualitative.Bold,
                                 template="plotly_white")

            fig_bar.update_layout(yaxis_title="MR Name", xaxis_title="Total Visits", height=max(400, len(mr_visit_counts)*30))
            st.plotly_chart(fig_bar, use_container_width=True, theme=None)
        else:
            st.info("No visit data available for performance graph.")
        
    # Aggregate pie for entire region/HQ client mix
    if not visits.empty:
        st.markdown("---")
        st.subheader("Client Visit Mix")
        type_counts = visits['Client_Type'].value_counts().reset_index()
        type_counts.columns = ['Client Type', 'Count']
        
        fig_pie = px.pie(type_counts, names='Client Type', values='Count', 
                         title="Overall Client Type Visited", hole=0.3,
                         color_discrete_sequence=px.colors.qualitative.Pastel,
                             template="plotly_white")

        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True, theme=None)

