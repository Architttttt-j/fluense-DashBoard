import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import streamlit as st

@st.cache_data
def load_mock_data():
    np.random.seed(42)
    random.seed(42)
    
    # 1. MRs
    regions = ['Baner', 'Kothrud', 'Hinjewadi', 'Viman Nagar', 'Kalyani Nagar']
    headquarter = 'Pune' # Pune has multiple regions
    
    mrs = pd.DataFrame({
        'MR_ID': [f'MR{str(i).zfill(3)}' for i in range(1, 26)], # 25 MRs
        'Name': [f'Representative {i}' for i in range(1, 26)],
        'Region': np.random.choice(regions, 25),
        'Headquarter': [headquarter] * 25
    })
    
    # 2. Clients
    client_types = ['Doctor', 'Retailer', 'Stockist']
    clients = []
    
    # 300 clients per region (100 each)
    client_id_counter = 1
    for region in regions:
        for ctype in client_types:
            for _ in range(100):
                clients.append({
                    'Client_ID': f'C{str(client_id_counter).zfill(4)}',
                    'Name': f'{ctype} {client_id_counter}',
                    'Type': ctype,
                    'Region': region
                })
                client_id_counter += 1
                
    clients_df = pd.DataFrame(clients)
    
    # Products
    products = ['FluenZex', 'CofFlu', 'ReliefPlus', 'OxiMax', 'VitaBoost', 'GastroHeal']
    
    # 3. Attendance (Last 30 days)
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=30)
    dates = [start_date + timedelta(days=i) for i in range(31)]
    
    attendance = []
    visits = []
    
    for _, mr in mrs.iterrows():
        mr_id = mr['MR_ID']
        mr_region = mr['Region']
        mr_clients = clients_df[clients_df['Region'] == mr_region]
        
        for date in dates:
            # Skip some days for realistic attendance (e.g., weekends)
            if date.weekday() >= 5: # 5=Sat, 6=Sun
                continue
                
            # Randomly 5% absent
            if random.random() < 0.05:
                continue
                
            in_time = datetime.combine(date, datetime.strptime('09:00', '%H:%M').time()) + timedelta(minutes=random.randint(0, 60))
            out_time = in_time + timedelta(hours=8) + timedelta(minutes=random.randint(-30, 60))
            
            attendance.append({
                'MR_ID': mr_id,
                'Date': date,
                'Check_In': in_time.time(),
                'Check_Out': out_time.time(),
                'Location_In': f'{mr_region} Loc A',
                'Location_Out': f'{mr_region} Loc B'
            })
            
            # 4. Visits
            # MR visits 8-15 clients per day
            num_visits = random.randint(8, 15)
            visited_clients = mr_clients.sample(min(num_visits, len(mr_clients)))
            
            # Spread visits across the day between in_time and out_time
            time_diff = (out_time - in_time).total_seconds()
            
            for i, (_, client) in enumerate(visited_clients.iterrows()):
                visit_time = in_time + timedelta(seconds=(time_diff / num_visits) * i) + timedelta(minutes=random.randint(-10, 10))
                
                # Number of products discussed
                num_products = random.randint(1, 3)
                discussed_products = random.sample(products, num_products)
                
                visits.append({
                    'Visit_ID': f'V_{mr_id}_{date.strftime("%Y%m%d")}_{i}',
                    'MR_ID': mr_id,
                    'Client_ID': client['Client_ID'],
                    'Client_Type': client['Type'],
                    'Date': date,
                    'Time': visit_time.time(),
                    'Products_Discussed': ', '.join(discussed_products)
                })
                
    attendance_df = pd.DataFrame(attendance)
    visits_df = pd.DataFrame(visits)
    
    return mrs, clients_df, attendance_df, visits_df
