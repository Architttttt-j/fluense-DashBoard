import streamlit as st
import importlib

# Attempt to use mr_profile logic for MR stats if user is an MR
try:
    import views.mr_profile as mr_profile_view
except ImportError:
    mr_profile_view = None

def render(username, credentials, mrs_df, clients_df, attendance_df, visits_df):
    user_info = credentials.get(username, {})
    
    st.title("My Profile")
    
    st.markdown("---")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        pic = user_info.get('profile_pic', "https://cdn-icons-png.flaticon.com/512/3135/3135715.png") # generic fallback avatar
        st.image(pic, width=150)
        
    with col2:
        st.header(user_info.get('name', username).title())
        st.subheader(f"Role: {user_info.get('role', 'Unknown')}")
        
        region_display = user_info.get('region') if user_info.get('region') else "Headquarter (All Regions)"
        st.markdown(f"**Region:** {region_display}")
        
    st.markdown("### Contact & Details")
    d1, d2 = st.columns(2)
    with d1:
        st.markdown(f"**Email:** {user_info.get('email', 'N/A')}")
        st.markdown(f"**Mobile:** {user_info.get('mobile', 'N/A')}")
    with d2:
        st.markdown(f"**Gender:** {user_info.get('gender', 'N/A')}")
        st.markdown(f"**Date of Joining:** {user_info.get('doj', 'N/A')}")
        st.markdown(f"**Login ID:** `{username}`")
        
    # If the user is an MR, show their specific stats here as well
    if user_info.get('role') == "MR":
        st.markdown("---")
        st.markdown("### My Performance & Activity")
        if mr_profile_view:
             # We reuse the logic from mr_profile but force the selection to only this single MR
             # Filter the dfs down to ONLY this MR
             my_mr_id = user_info.get('mr_id_ref')
             if my_mr_id:
                  my_mrs_df = mrs_df[mrs_df['MR_ID'] == my_mr_id]
                  my_attendance = attendance_df[attendance_df['MR_ID'] == my_mr_id]
                  my_visits = visits_df[visits_df['MR_ID'] == my_mr_id]
                  
                  # Hack to bypass the selectbox in mr_profile.py: 
                  # We'll just write custom view here instead of hacking the module.
                  
                  today = my_attendance['Date'].max() if not my_attendance.empty else None
                  
                  st.markdown("#### Last Working Day's Activity")
                  c1, c2 = st.columns(2)
                  with c1:
                      st.markdown("**Attendance:**")
                      today_att = my_attendance[my_attendance['Date'] == today] if today else None
                      if today_att is not None and not today_att.empty:
                          att = today_att.iloc[0]
                          st.success(f"🟢 **In:** {att['Check_In'].strftime('%H:%M')} ({att['Location_In']})")
                          st.error(f"🔴 **Out:** {att['Check_Out'].strftime('%H:%M')} ({att['Location_Out']})")
                      else:
                          st.warning("No attendance recorded for the last working day.")
                  with c2:
                      st.markdown("**Performance:**")
                      today_vis = my_visits[my_visits['Date'] == today] if today else []
                      st.metric("Clients Visited", len(today_vis))
                      
                  st.markdown("#### Recent Attendance Log")
                  if not my_attendance.empty:
                      st.dataframe(my_attendance.sort_values(by='Date', ascending=False).head(5)[['Date', 'Check_In', 'Check_Out', 'Location_In', 'Location_Out']],
                                   use_container_width=True)
                  else:
                      st.info("No attendance records.")
        else:
             st.info("Performance stats unavailable.")
