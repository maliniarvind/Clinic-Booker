from flask import Flask, request, redirect, session
from datetime import datetime
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'clinic_secret'

# Fake appointments storage (Day 6 = Real DB)
appointments = {
    '10:00': {'patient': 'Ram Kumar', 'reason': 'Fever Checkup', 'status': 'confirmed'},
    '11:30': {'patient': 'Sita Devi', 'reason': 'Diabetes Review', 'status': 'confirmed'},
    '14:00': {'patient': 'Rajesh Gupta', 'reason': 'Blood Pressure', 'status': 'cancelled'},
    '16:30': {'patient': 'Anita Sharma', 'reason': 'General Checkup', 'status': 'pending'}
}

def init_db():
    conn = sqlite3.connect('clinic.db')
    conn.execute('CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)')
    conn.commit()
    conn.close()
init_db()

def get_greeting():
    hour = datetime.now().hour
    if 5 <= hour < 12: return "Good Morning"
    elif 12 <= hour < 17: return "Good Afternoon"
    else: return "Good Evening"

@app.route('/')
def home():
    return '''
    <h1>🏥 Clinic Booker - Patient Booking LIVE</h1>
    <p><a href='/doctor-login'>Doctor Login</a> | <a href='/book-appointment'>Patients Book Here</a> | <a href='/register'>Register Clinic</a></p>
    '''

@app.route('/book-appointment', methods=['GET', 'POST'])
def book_appointment():
    if request.method == 'POST':
        patient_name = request.form['patient_name']
        phone = request.form['phone']
        time_slot = request.form['time_slot']
        reason = request.form['reason']
        
        # Fake booking (Day 6 = Real DB storage)
        appointments[time_slot] = {
            'patient': patient_name,
            'phone': phone,
            'reason': reason,
            'status': 'pending'
        }
        
        return f'''
        <h2>✅ Appointment BOOKED {patient_name}!</h2>
        <p>📅 Time: {time_slot} | Reason: {reason}</p>
        <p>Doctor will confirm soon. <a href='/book-appointment'>Book Another</a></p>
        '''
    
    return '''
    <h2>📅 Book Appointment (Sarita Vihar Clinics)</h2>
    <form method="post">
        Full Name: <input name="patient_name" required style="width:300px;padding:10px;"><br><br>
        Phone: <input name="phone" required style="width:300px;padding:10px;"><br><br>
        Time Slot: 
        <select name="time_slot" style="width:320px;padding:10px;">
            <option value="10:00">10:00 AM</option>
            <option value="11:30">11:30 AM</option>
            <option value="14:00">2:00 PM</option>
            <option value="16:30">4:30 PM</option>
        </select><br><br>
        Reason: <input name="reason" placeholder="Fever, Checkup, etc" style="width:300px;padding:10px;" required><br><br>
        <button style="background:#4f46e5;color:white;padding:15px 30px;border:none;border-radius:10px;font-size:16px;">Book Appointment</button>
    </form>
    <p><a href='/'>← Home</a></p>
    '''

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed = generate_password_hash(password)
        conn = sqlite3.connect('clinic.db')
        conn.execute('INSERT OR REPLACE INTO users (username, password) VALUES (?, ?)', (username, hashed))
        conn.commit()
        conn.close()
        return f'<h2>✅ Clinic {username} REGISTERED! <a href="/doctor-login">Login Now</a></h2>'
    return '''
    <h2>🏥 Register Your Clinic (FREE)</h2>
    <form method="post">
        Clinic Name: <input name="username" required><br><br>
        Password: <input name="password" type="password" required><br><br>
        <button>Register Clinic</button>
    </form>
    '''

@app.route('/doctor-login', methods=['GET', 'POST'])
def doctor_login():
    return login()

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('clinic.db')
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        if user and check_password_hash(user[1], password):
            session['username'] = username
            return redirect('/dashboard')
        return '<h2>❌ Wrong login. <a href="/register">Register first</a></h2>'
    return '''
    <h2>🔐 Doctor Login</h2>
    <form method="post">
        Clinic Name: <input name="username" required><br><br>
        Password: <input name="password" type="password" required><br><br>
        <button>Login to Dashboard</button>
    </form>
    '''

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect('/doctor-login')
    username = session['username']
    
    return f'''
<!DOCTYPE html>
<html><head><title>{username} Dashboard</title>
<style>*{{margin:0;padding:0;box-sizing:border-box;}}body{{font-family:'Segoe UI';background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);padding:20px;}}.container{{max-width:1000px;margin:auto;background:white;border-radius:20px;box-shadow:0 20px 40px rgba(0,0,0,0.1);}}.header{{background:#4f46e5;color:white;padding:30px;text-align:center;}}.welcome{{font-size:2.5em;}}.content{{padding:40px;}}.stats{{display:flex;gap:20px;margin-bottom:40px;}}.stat-card{{flex:1;background:linear-gradient(135deg,#10b981,#059669);color:white;padding:25px;border-radius:15px;text-align:center;}}.stat-number{{font-size:3em;}}table{{width:100%;border-collapse:collapse;border-radius:12px;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,0.1);}}th{{background:#4f46e5;color:white;padding:18px;}}td{{padding:18px;border-bottom:1px solid #eee;}}.status{{padding:8px 16px;border-radius:25px;font-size:14px;font-weight:500;}}.confirmed{{background:#10b981;color:white;}}.pending{{background:#f59e0b;color:white;}}.cancelled{{background:#ef4444;color:white;}}.btn{{background:#4f46e5;color:white;padding:12px 24px;border-radius:10px;text-decoration:none;}}</style></head>
<body><div class="container">
<div class="header"><div class="welcome">🏥 Welcome back, Dr. {username}!</div><div>Today\'s Appointments - PATIENT BOOKING LIVE ✅</div></div>
<div class="content">
<div class="stats">
<div class="stat-card"><div class="stat-number">{len([a for a in appointments.values() if a['status'] != 'cancelled'])}</div><div>Today\'s Appointments</div></div>
<div class="stat-card"><div class="stat-number">{len([a for a in appointments.values() if a['status'] == 'confirmed'])}</div><div>Confirmed</div></div>
<div class="stat-card"><div class="stat-number">{len([a for a in appointments.values() if a['status'] == 'pending'])}</div><div>Pending</div></div>
</div>
<table><tr><th>Time</th><th>Patient</th><th>Phone</th><th>Reason</th><th>Status</th></tr>'''
    
    for time_slot, appt in appointments.items():
        status_class = "confirmed" if appt['status'] == 'confirmed' else "pending" if appt['status'] == 'pending' else "cancelled"
        dashboard += f'''
        <tr><td><strong>{time_slot}</strong></td><td>{appt['patient']}</td><td>{appt.get('phone', 'N/A')}</td><td>{appt['reason']}</td><td><span class="status {status_class}">{appt['status'].title()}</span></td></tr>'''
    
    dashboard += '''
    </table><div style="text-align:center;margin-top:40px;"><a href="/doctor-login" class="btn">← Logout</a> | <a href="/book-appointment" class="btn">Share Booking Link</a></div></div></div></body></html>'''

if __name__ == '__main__':
    app.run(debug=True)
