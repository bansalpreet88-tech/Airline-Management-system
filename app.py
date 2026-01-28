from flask import Flask, render_template, request, redirect, session, flash
from psycopg2 import Error
from datetime import datetime
from flask import jsonify
import psycopg2

app = Flask(__name__)
app.secret_key = 'your_secure_secret_key_here'  # Use a strong, unique key

NEONDB_CONNECTION_STRING="postgresql://neondb_owner:npg_Rk8WYPB5rMaV@ep-sparkling-darkness-ahbhgr37-pooler.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

# Database connection function
def get_db_connection():
    try:
        conn = psycopg2.connect(NEONDB_CONNECTION_STRING)
        print("Connected to neonDB successfully!")
        return conn
    except Error as e:
        print(f"Error connecting to PostgreSQL: {e}")
        return None

# Middleware to check login status
def login_required(role=None):
    def decorator(f):
        def wrapper(*args, **kwargs):
            if 'username' not in session:
                flash("Please log in first.", "error")
                return redirect('/')
            if role and session.get('role') != role:
                flash("Unauthorized access.", "error")
                return redirect('/')
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__  # Preserve function name for Flask
        return wrapper
    return decorator

@app.route('/')
def login_page():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    role = request.form.get('role')  # New: Get role from dropdown

    if not username or not password or not role:
        flash("Username, password, and role are required.", "error")
        return redirect('/')

    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/')

    try:
        cursor = conn.cursor()
        # Check credentials against Users table with role
        cursor.execute("SELECT Role FROM Users WHERE Username=%s AND Password=%s AND Role=%s", (username, password, role))
        user_role = cursor.fetchone()
        if user_role:
            session['username'] = username
            session['role'] = user_role[0]
            flash(f"Welcome, {username}!", "success")
            return redirect('/admin' if user_role[0] == 'Admin' else '/book_ticket')  # Users go to booking
        else:
            flash("Invalid credentials or role.", "error")
    except Error as e:
        flash(f"Login error: {e}", "error")
    finally:
        cursor.close()
        conn.close()
    return redirect('/')

@app.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('role', None)
    flash("Logged out successfully.", "success")
    return redirect('/')

@app.route('/admin', methods=['GET', 'POST'])
@login_required('Admin')
def admin_dashboard():
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/')

    cursor = None   # ✅ IMPORTANT

    try:
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM Flight")
        flights = cursor.fetchall()

        cursor.execute("SELECT * FROM Employees")
        employees = cursor.fetchall()

        cursor.execute("SELECT * FROM Flight_crew")
        flight_crew = cursor.fetchall()

        passengers = None
        selected_flight = None

        if request.method == 'POST':
            action = request.form.get('action')
            flight_id = request.form.get('flight_id')

            if action == 'view_passengers' and flight_id:
                cursor.execute("""
                    SELECT p.PNR, p.Name
                    FROM Passenger p
                    JOIN Ticket t ON p.PNR = t.PNR
                    WHERE t.Flight_id = %s
                """, (flight_id,))
                passengers = cursor.fetchall()
                selected_flight = flight_id

        return render_template(
            'admin.html',
            flights=flights,
            employees=employees,
            flight_crew=flight_crew,
            passengers=passengers,
            selected_flight=selected_flight
        )

    except Exception as e:
        flash(f"Database error: {e}", "error")
        return redirect('/admin')

    finally:
        if cursor is not None:   # ✅ SAFE CLOSE
            cursor.close()
        if conn is not None:
            conn.close()

@app.route('/user')
@login_required('User')
def user_dashboard():
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/')

    try:
        cursor = conn.cursor()
        # Fetch user's tickets
        cursor.execute("""
            SELECT t.Ticket_id, t.PNR, t.Flight_id, t.Seat_no, t.Booking_date, t.Class, t.Price
            FROM Ticket t
            JOIN Passenger p ON t.PNR = p.PNR
            WHERE p.Username = %s
        """, (session['username'],))
        tickets = cursor.fetchall()
        print(f"Tickets for {session['username']}: {tickets}")  # Debug

        # Fetch flight status
        cursor.execute("""
            SELECT Flight_id, Source, Destination, Scheduled_date, Flight_status
            FROM Flight
        """)
        flight_status = cursor.fetchall()
        print(f"Flight status: {flight_status}")  # Debug

        return render_template('user.html', tickets=tickets, flight_status=flight_status, username=session['username'])
    except Error as e:
        flash(f"Error fetching data: {e}", "error")
        return redirect('/user')
    finally:
        cursor.close()
        conn.close()

@app.route('/book_ticket', methods=['GET', 'POST'])
@login_required('User')
def book_ticket():
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/user')

    try:
        cursor = conn.cursor()
        if request.method == 'POST':
            name = request.form.get('name')
            age = request.form.get('age')
            gender = request.form.get('gender')
            email = request.form.get('email')
            phone = request.form.get('phone')
            address = request.form.get('address')
            flight_id = request.form.get('flight_id')
            ticket_class = request.form.get('class')
            username = session['username']  # New: Use logged-in username

            if not all([name, age, gender, email, phone, address, flight_id, ticket_class]):
                flash("All fields are required.", "error")
                return redirect('/book_ticket')

            args = [name, age, gender, email, phone, address, flight_id, ticket_class, username, None, None]
            result_args = cursor.callproc('BookTicket', args)
            pnr = result_args[-2]
            ticket_id = result_args[-1]
            conn.commit()
            flash(f"Ticket booked successfully! PNR: {pnr}, Ticket ID: {ticket_id}", "success")
            return redirect('/user')

        cursor.execute("""
            SELECT Flight_id, Source, Destination, Scheduled_date, Price, 
                   GetAvailableSeats(Flight_id) AS Available_seats 
            FROM Flight
            WHERE GetAvailableSeats(Flight_id) > 0
        """)
        raw_flights = cursor.fetchall()
        flights = [(f[0], f[1], f[2], f[3], f[4], f[5]) for f in raw_flights]
        return render_template('book_ticket.html', flights=flights)
    except Exception as e:
        conn.rollback()
        flash(f"Booking error: {e}", "error")
        return redirect('/book_ticket')
    finally:
        cursor.close()
        conn.close()
@app.route('/cancel_ticket/<ticket_id>')
@login_required('User')
def cancel_ticket(ticket_id):
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/user')

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT PNR FROM Ticket WHERE Ticket_id = %s", (ticket_id,))
        pnr = cursor.fetchone()
        if not pnr:
            flash("Ticket not found.", "error")
            return redirect('/user')

        cursor.execute("DELETE FROM Ticket WHERE Ticket_id = %s", (ticket_id,))
        cursor.execute("DELETE FROM Passenger WHERE PNR = %s", (pnr[0],))
        conn.commit()
        flash("Ticket cancelled successfully!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error cancelling ticket: {e}", "error")
    finally:
        cursor.close()
        conn.close()
    return redirect('/user')

@app.route('/flight_passengers', methods=['GET', 'POST'])
@login_required('Admin')
def flight_passengers():
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/admin')

    try:
        cursor = conn.cursor()
        if request.method == 'POST':
            flight_id = request.form.get('flight_id')
            if not flight_id:
                flash("Flight ID is required.", "error")
                return redirect('/admin')

            cursor.execute("SELECT COUNT(*) FROM Flight WHERE Flight_id = %s", (flight_id,))
            if cursor.fetchone()[0] == 0:
                flash("Invalid Flight ID.", "error")
                return redirect('/admin')

            cursor.execute("""
                SELECT p.PNR, p.Name 
                FROM Passenger p
                JOIN Ticket t ON p.PNR = t.PNR
                WHERE t.Flight_id = %s
            """, (flight_id,))
            passengers = cursor.fetchall()

            cursor.execute("SELECT Flight_id, Source, Destination, Scheduled_date FROM Flight")
            flights = cursor.fetchall()
            return render_template('admin.html', flights=flights, passengers=passengers, selected_flight=flight_id,
                                 employees=cursor.execute("SELECT * FROM Employees").fetchall(),
                                 flight_crew=cursor.execute("SELECT * FROM Flight_crew").fetchall())

        cursor.execute("SELECT Flight_id, Source, Destination, Scheduled_date FROM Flight")
        flights = cursor.fetchall()
        return render_template('admin.html', flights=flights, passengers=None, selected_flight=None,
                             employees=cursor.execute("SELECT * FROM Employees").fetchall(),
                             flight_crew=cursor.execute("SELECT * FROM Flight_crew").fetchall())
    except Exception as e:
        flash(f"Error fetching passengers: {e}", "error")
        return redirect('/admin')
    finally:
        cursor.close()
        conn.close()

@app.route('/flight_status')
@login_required('User')
def flight_status():
    conn = get_db_connection()
    if conn is None:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT Flight_id, Source, Destination, Scheduled_date, Flight_status FROM Flight")
        flights = cursor.fetchall()
        return jsonify(flights)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

@app.route('/add_flight', methods=['POST'])
@login_required('Admin')
def add_flight():
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/admin')

    try:
        cursor = conn.cursor()
        flight_id = request.form.get('flight_id')
        scheduled_date = request.form.get('scheduled_date')
        source = request.form.get('source')
        destination = request.form.get('destination')
        price = request.form.get('price')
        capacity = request.form.get('capacity', 100)  # Default if not provided
        departure_time = request.form.get('departure_time', '08:00:00')
        arrival_time = request.form.get('arrival_time', '11:00:00')
        plane_type = request.form.get('plane_type', 'Boeing 737')
        crew_count = request.form.get('crew_count', 0)

        if not all([flight_id, scheduled_date, source, destination, price]):
            flash("Required fields missing.", "error")
            return redirect('/admin')

        cursor.callproc('AddFlight', [flight_id, scheduled_date, source, destination, price, 
                                      capacity, departure_time, arrival_time, plane_type, crew_count])
        conn.commit()
        flash("Flight added successfully!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error adding flight: {e}", "error")
    finally:
        cursor.close()
        conn.close()
    return redirect('/admin')

@app.route('/add_employee', methods=['POST'])
@login_required('Admin')
def add_employee():
    print("Add employee route hit")
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/admin')

    try:
        cursor = conn.cursor()
        emp_id = request.form.get('emp_id')
        name = request.form.get('name')
        role = request.form.get('role')
        email = request.form.get('email')
        phone_no = request.form.get('phone_no')
        salary = request.form.get('salary')
        print(f"Form data: {emp_id}, {name}, {role}, {email}, {phone_no}, {salary}")
        
        if not all([emp_id, name, role, email, phone_no, salary]):
            flash("All fields are required.", "error")
            print("Missing fields")
            return redirect('/admin')

        cursor.execute("""
            INSERT INTO Employees (Emp_id, Name, Role, Email, Phone_no, Salary, Airline_name)
            VALUES (%s, %s, %s, %s, %s, %s, 'AirX')
        """, (emp_id, name, role, email, phone_no, salary))
        conn.commit()
        print("Employee inserted")
        flash("Employee added successfully!", "success")
    except Exception as e:
        conn.rollback()
        print(f"DB Error: {e}")
        flash(f"Error adding employee: {e}", "error")
    finally:
        cursor.close()
        conn.close()
    return redirect('/admin')

@app.route('/delete_employee/<emp_id>')
@login_required('Admin')
def delete_employee(emp_id):
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/admin')

    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Flight_crew WHERE Emp_id = %s", (emp_id,))
        cursor.execute("DELETE FROM Employees WHERE Emp_id = %s", (emp_id,))
        conn.commit()
        flash("Employee deleted successfully!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error deleting employee: {e}", "error")
    finally:
        cursor.close()
        conn.close()
    return redirect('/admin')

@app.route('/delete_crew/<flight_id>/<emp_id>')
@login_required('Admin')
def delete_crew(flight_id, emp_id):
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/admin')

    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Flight_crew WHERE Flight_id = %s AND Emp_id = %s", (flight_id, emp_id))
        conn.commit()
        flash("Crew assignment removed successfully!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error removing crew: {e}", "error")
    finally:
        cursor.close()
        conn.close()
    return redirect('/admin')

@app.route('/assign_crew', methods=['POST'])
@login_required('Admin')
def assign_crew():
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/admin')

    try:
        cursor = conn.cursor()
        flight_id = request.form.get('flight_id')
        emp_id = request.form.get('emp_id')
        role = request.form.get('role')
        shift_hours = request.form.get('shift_hours', 8)

        if not all([flight_id, emp_id, role]):
            flash("Required fields missing.", "error")
            return redirect('/admin')

        cursor.execute("""
            INSERT INTO Flight_crew (Flight_id, Emp_id, Role, Shift_hours)
            VALUES (%s, %s, %s, %s)
        """, (flight_id, emp_id, role, shift_hours))
        conn.commit()
        flash("Crew assigned successfully!", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error assigning crew: {e}", "error")
    finally:
        cursor.close()
        conn.close()
    return redirect('/admin')

@app.route('/delete_flight/<flight_id>')
@login_required('Admin')
def delete_flight(flight_id):
    conn = get_db_connection()
    if conn is None:
        flash("Database connection failed.", "error")
        return redirect('/admin')

    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Flight WHERE Flight_id=%s", (flight_id,))
        conn.commit()
        flash("Flight deleted successfully!", "success")
    except Error as e:
        conn.rollback()
        flash(f"Error deleting flight: {e}", "error")
    finally:
        cursor.close()
        conn.close()
    return redirect('/admin')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)