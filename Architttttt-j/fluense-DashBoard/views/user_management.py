import streamlit as st
import pandas as pd

def render(mrs_df, credentials, role, region):
    title_suffix = f"- {region} Region" if role == "Regional Admin" else "- Headquarter (Pune)"
    st.title(f"User Management {title_suffix}")
    
    # Filter visible users based on role
    # Head Admin sees everyone.
    # Regional Admin only sees MRs in their region.
    if role == "Regional Admin":
        visible_mrs = mrs_df[mrs_df['Region'] == region].copy()
        visible_creds = {k: v for k, v in credentials.items() if v['region'] == region and v['role'] != 'Head-Admin'}
    else:
        visible_mrs = mrs_df.copy()
        visible_creds = credentials.copy()

    st.markdown("---")
    st.subheader("Manage Admin Accounts")
    
    if visible_creds:
        cred_data = []
        for uname, info in visible_creds.items():
            cred_data.append({
                "Username": uname,
                "Role": info["role"],
                "Region": info["region"] if info["region"] else "All (HQ)"
            })
        
        creds_df = pd.DataFrame(cred_data)
        st.dataframe(creds_df, use_container_width=True)
        
        # col1 was for status update, removed.
        # col2 is for impersonation.
        st.markdown("#### 🎭 Impersonate Admin")
        with st.form("impersonate_admin"):
            impersonatable = [u for u in creds_df['Username'].tolist() if u != st.session_state['user']]
            target_impersonate = st.selectbox("Select Admin to Login As", impersonatable)
            
            submit_impersonate = st.form_submit_button("Login As...")
            if submit_impersonate and target_impersonate:
                st.session_state['impersonator_user'] = st.session_state['user']
                st.session_state['impersonator_role'] = st.session_state['role']
                st.session_state['impersonator_region'] = st.session_state['region']
                st.session_state['user'] = target_impersonate
                st.session_state['role'] = st.session_state['credentials'][target_impersonate]['role']
                st.session_state['region'] = st.session_state['credentials'][target_impersonate]['region']
                st.rerun()

        st.markdown("#### ➕ Create New User Account")
        with st.form("create_user_form"):
            new_user_login = st.text_input("New User Login ID")
            new_user_pwd = st.text_input("Password", type="password")
            new_user_name = st.text_input("Full Name")
            
            c1, c2 = st.columns(2)
            with c1:
                new_user_role = st.selectbox("Role", ["MR", "Regional Admin"])
                new_user_email = st.text_input("Email", value="")
                new_user_gender = st.selectbox("Gender", ["Select", "Male", "Female", "Other"])
            with c2:
                new_user_region = st.text_input("Region Name")
                new_user_mobile = st.text_input("Mobile Number", value="")
                new_user_doj = st.date_input("Date of Joining")
            
            submit_create_user = st.form_submit_button("Create Account")
            if submit_create_user:
                if new_user_login in st.session_state['credentials']:
                    st.error("Login ID already exists.")
                elif not all([new_user_login, new_user_pwd, new_user_name, new_user_region]):
                    st.error("Please fill Name, Login, Password, and Region.")
                else:
                    mr_id_ref = new_user_login.upper() if new_user_role == "MR" else None
                    st.session_state['credentials'][new_user_login] = {
                        "password": new_user_pwd,
                        "role": new_user_role,
                        "region": new_user_region,
                        "name": new_user_name,
                        "gender": new_user_gender,
                        "mobile": new_user_mobile,
                        "email": new_user_email if new_user_email else f"{new_user_login}@fluense.com",
                        "doj": str(new_user_doj),
                        "mr_id_ref": mr_id_ref
                    }
                    
                    if new_user_role == "MR":
                        new_row_df = pd.DataFrame([{
                            "MR_ID": mr_id_ref,
                            "Name": new_user_name,
                            "Region": new_user_region,
                            "Headquarter": "Pune"
                        }])
                        st.session_state['mrs_df'] = pd.concat([st.session_state['mrs_df'], new_row_df], ignore_index=True)
                        
                    st.success(f"Created {new_user_role}: {new_user_name}")
                    st.rerun()

    st.markdown("---")
    st.subheader("Edit User Account")
    # Admins can edit accounts. Head Admin -> All, Regional Admin -> Only MRs in region
    editable_users = visible_mrs['MR_ID'].apply(lambda x: x.lower()).tolist()
    if role == "Head-Admin":
        # Add admins to editable list, excluding super admin to prevent accidents
        editable_users.extend([u for u, info in credentials.items() if info['role'] == "Regional Admin"])
    
    if editable_users:
        user_to_edit = st.selectbox("Select User to Edit", ["Select..."] + editable_users)
        
        if user_to_edit != "Select...":
            user_info = credentials.get(user_to_edit, {})
            with st.form("edit_user_form"):
                e_name = st.text_input("Full Name", value=user_info.get("name", ""))
                e_pwd = st.text_input("Password", value=user_info.get("password", ""), type="password")
                
                ec1, ec2 = st.columns(2)
                with ec1:
                    e_role = st.selectbox("Role", ["MR", "Regional Admin"], index=0 if user_info.get("role") == "MR" else 1, disabled=(role!="Head-Admin"))
                    e_region = st.text_input("Region Name", value=user_info.get("region", ""), disabled=(role!="Head-Admin"))
                    e_gender = st.selectbox("Gender", ["Select", "Male", "Female", "Other"], index=["Select", "Male", "Female", "Other"].index(user_info.get("gender", "Select")) if user_info.get("gender", "Select") in ["Select", "Male", "Female", "Other"] else 0)
                with ec2:
                    e_mobile = st.text_input("Mobile Number", value=user_info.get("mobile", ""))
                    e_email = st.text_input("Email", value=user_info.get("email", ""))
                    
                    try:
                        existing_date = pd.to_datetime(user_info.get("doj", "2024-01-01")).date()
                    except:
                        existing_date = pd.to_datetime("2024-01-01").date()
                        
                    e_doj = st.date_input("Date of Joining", value=existing_date)
                    
                submit_edit_user = st.form_submit_button("Save Changes")
                if submit_edit_user:
                    st.session_state['credentials'][user_to_edit].update({
                        "name": e_name,
                        "password": e_pwd,
                        "role": e_role,
                        "region": e_region,
                        "gender": e_gender,
                        "mobile": e_mobile,
                        "email": e_email,
                        "doj": str(e_doj)
                    })
                    
                    if user_info.get("role") == "MR" and user_to_edit.upper() in st.session_state['mrs_df']['MR_ID'].values:
                        idx = st.session_state['mrs_df'].index[st.session_state['mrs_df']['MR_ID'] == user_to_edit.upper()].tolist()[0]
                        st.session_state['mrs_df'].at[idx, 'Name'] = e_name
                        st.session_state['mrs_df'].at[idx, 'Region'] = e_region
                        
                    st.success(f"Updated account details for {user_to_edit}")
                    st.rerun()

    st.markdown("---")
    if not visible_mrs.empty:
        mr_list = visible_mrs.apply(lambda row: f"{row['Name']} ({row['MR_ID']}) - {row['Region']}", axis=1).tolist()
        
        st.markdown("#### Remove MR")
        with st.form("remove_mr"):
            target_mr_remove = st.selectbox("Select MR to Remove", mr_list, key="mr_sel_remove")
            st.warning("Warning: This action will permanently remove them from the list.")
            submit_mr_remove = st.form_submit_button("Remove MR", type="primary")
            
            if submit_mr_remove:
                mr_id = target_mr_remove.split('(')[1].split(')')[0]
                st.session_state['mrs_df'] = st.session_state['mrs_df'][st.session_state['mrs_df']['MR_ID'] != mr_id]
                # Also remove from credentials
                login_id = mr_id.lower()
                if login_id in st.session_state['credentials']:
                    del st.session_state['credentials'][login_id]
                st.success(f"{target_mr_remove.split('(')[0]} has been removed.")
                st.rerun()

        if role == "Regional Admin":
            st.markdown("---")
            with st.expander("➕ Create New MR"):
                with st.form("create_mr_form"):
                    new_mr_login = st.text_input("New MR Login ID (e.g., mr100)")
                    new_mr_pwd = st.text_input("Password (Default 123)", value="123", type="password")
                    new_mr_name = st.text_input("Full Name")
                    
                    new_mr_region = region
                    st.info(f"Adding MR to your region: {region}")
                    
                    # New fields
                    c1, c2 = st.columns(2)
                    with c1:
                        new_mr_email = st.text_input("Email", value="")
                        new_mr_gender = st.selectbox("Gender", ["Select", "Male", "Female", "Other"])
                    with c2:
                        new_mr_mobile = st.text_input("Mobile Number", value="")
                        new_mr_doj = st.date_input("Date of Joining")
                    
                    submit_create_mr = st.form_submit_button("Create MR")
                    if submit_create_mr:
                        if new_mr_login in st.session_state['credentials']:
                            st.error("Login ID already exists.")
                        elif not all([new_mr_login, new_mr_pwd, new_mr_name]):
                            st.error("Please fill Login, Password and Name.")
                        else:
                            mr_id_formatted = new_mr_login.upper()
                            st.session_state['credentials'][new_mr_login] = {
                                "password": new_mr_pwd,
                                "role": "MR",
                                "region": new_mr_region,
                                "name": new_mr_name,
                                "gender": new_mr_gender,
                                "mobile": new_mr_mobile,
                                "email": new_mr_email if new_mr_email else f"{new_mr_login}@fluense.com",
                                "doj": str(new_mr_doj),
                                "mr_id_ref": mr_id_formatted
                            }
                            
                            new_row_df = pd.DataFrame([{
                                "MR_ID": mr_id_formatted,
                                "Name": new_mr_name,
                                "Region": new_mr_region,
                                "Headquarter": "Pune"
                            }])
                            st.session_state['mrs_df'] = pd.concat([st.session_state['mrs_df'], new_row_df], ignore_index=True)
                            
                            st.success(f"Created MR: {new_mr_name}")
                            st.rerun()
                        
        st.markdown("#### Current MR Directory")
        st.dataframe(visible_mrs[['MR_ID', 'Name', 'Region']], use_container_width=True)
    else:
        st.info("No MRs found for your region.")
