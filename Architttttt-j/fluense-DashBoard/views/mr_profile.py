import streamlit as st
import plotly.express as px
import pandas as pd
from datetime import datetime

def render(mrs, clients, attendance, visits):
    st.title("Individual MR Profile")
    
    if mrs.empty:
        st.warning("No MRs found for the selected criteria.")
        return
        
    # Select MR - improve select visibility in dark mode
    mr_list = mrs.apply(lambda row: f"{row['Name']} ({row['MR_ID']}) - {row['Region']}", axis=1).tolist()
    select_label = "<span style='color:#f5f5f5;'>Select Medical Representative</span>" if st.session_state.get('dark_mode') else "Select Medical Representative"
    selected_mr_display = st.selectbox(select_label, mr_list)
    selected_mr_id = selected_mr_display.split('(')[1].split(')')[0]
    
    mr_info = mrs[mrs['MR_ID'] == selected_mr_id].iloc[0]
    
    # Header styling - improved dark mode
    if st.session_state.get('dark_mode'):
        header_bg = "#fff3e0"
        header_text = "#f5f5f5"
        sub_text = "#bdbdbd"
        border_color = "#00bcd4"
    else:
        header_bg = "#fff3e0"
        header_text = "#1e3d59"
        sub_text = "#555"
        border_color = "#ff6e40"

    st.markdown(f"""
    <div style='background-color:{header_bg}; padding:20px; border-radius:10px; border-left: 5px solid {border_color}; margin-bottom: 20px; border: 1px solid {border_color};'>
        <h2 style='margin:0; color:{header_text} !important;'>{mr_info['Name']}</h2>
        <p style='margin:0; color:{sub_text};'><strong>ID:</strong> {mr_info['MR_ID']} | <strong>Region:</strong> {mr_info['Region']} | <strong>HQ:</strong> {mr_info['Headquarter']}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Fetch MR specific data
    mr_attendance = attendance[attendance['MR_ID'] == selected_mr_id]
    mr_visits = visits[visits['MR_ID'] == selected_mr_id]
    
    # Today's Activity
    today = attendance['Date'].max() # use the latest known date as 'today'
    today_att = mr_attendance[mr_attendance['Date'] == today]
    today_vis = mr_visits[mr_visits['Date'] == today]
    
    st.markdown("### Last Working Day's Activity")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Attendance:**")
        if not today_att.empty:
            att = today_att.iloc[0]
            if st.session_state.get('dark_mode'):
                st.markdown(f"<span style='color:#4caf50;'>🟢 <b>In:</b> {att['Check_In'].strftime('%H:%M')} ({att['Location_In']})</span>", unsafe_allow_html=True)
                st.markdown(f"<span style='color:#f44336;'>🔴 <b>Out:</b> {att['Check_Out'].strftime('%H:%M')} ({att['Location_Out']})</span>", unsafe_allow_html=True)
            else:
                st.success(f"🟢 **In:** {att['Check_In'].strftime('%H:%M')} ({att['Location_In']})")
                st.error(f"🔴 **Out:** {att['Check_Out'].strftime('%H:%M')} ({att['Location_Out']})")
        else:
            st.warning("No attendance recorded for the last working day.")
            
    with col2:
        st.markdown("**Performance:**")
        if st.session_state.get('dark_mode'):
            st.markdown(f"<span style='color:#00bcd4; font-size:1.2rem;'><b>Clients Visited:</b> {len(today_vis)}</span>", unsafe_allow_html=True)
        else:
            st.metric("Clients Visited", len(today_vis))
    
    st.markdown("---")
    st.markdown("### Client Engagement Analytics")

    # Charts layout
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("#### Products Discussed")
        # Explode products and count
        if not mr_visits.empty:
            # Flatten products list
            all_products = []
            for entry in mr_visits['Products_Discussed']:
                all_products.extend([p.strip() for p in entry.split(',')])
            
            prod_df = pd.DataFrame(all_products, columns=['Product'])
            prod_counts = prod_df.value_counts().reset_index(name='Count')
            
            fig_prod = px.pie(prod_counts, names='Product', values='Count', hole=0.4,
                              color_discrete_sequence=px.colors.sequential.Plasma)
            st.plotly_chart(fig_prod, use_container_width=True, theme=None)
        else:
            st.info("No visit data available.")
            
    with c2:
        st.markdown("#### Client Types Visited")
        if not mr_visits.empty:
            type_counts = mr_visits['Client_Type'].value_counts().reset_index()
            type_counts.columns = ['Client Type', 'Count']
            
            fig_type = px.bar(type_counts, x='Client Type', y='Count', color='Client Type',
                              color_discrete_sequence=px.colors.qualitative.Bold,
                              template="plotly_dark" if st.session_state.get('dark_mode') else "plotly_white")

            fig_type.update_layout(showlegend=False)
            st.plotly_chart(fig_type, use_container_width=True, theme=None)
        else:
            st.info("No visit data available.")

    st.markdown("---")
    st.markdown("### View Visit Details")
    
    if not mr_visits.empty:
        # Show visits joined with Client Name
        merged_visits = pd.merge(mr_visits, clients[['Client_ID', 'Name']], on='Client_ID', how='left')
        display_cols = ['Date', 'Time', 'Client_Type', 'Name', 'Products_Discussed']
        st.dataframe(merged_visits.sort_values(by=['Date', 'Time'], ascending=[False, False])[display_cols],
                     use_container_width=True)
        
    st.markdown("### Recent Attendance Log")
    if not mr_attendance.empty:
        st.dataframe(mr_attendance.sort_values(by='Date', ascending=False).head(10)[['Date', 'Check_In', 'Check_Out', 'Location_In', 'Location_Out']],
                     use_container_width=True)
    else:
        st.info("No attendance records.")
