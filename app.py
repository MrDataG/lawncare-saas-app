from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Initialize DB
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            address TEXT,
            phone TEXT
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            date TEXT,
            service_type TEXT,
            amount REAL,
            paid TEXT
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = get_db_connection()

    customers = conn.execute('SELECT COUNT(*) FROM customers').fetchone()[0]
    
    revenue_result = conn.execute(
        'SELECT SUM(amount) FROM visits WHERE paid="Yes"'
    ).fetchone()[0]

    unpaid = conn.execute(
        'SELECT COUNT(*) FROM visits WHERE paid="No"'
    ).fetchone()[0]

    conn.close()

    revenue = revenue_result if revenue_result is not None else 0

    return render_template(
        'index.html',
        customers=customers,
        revenue=revenue,
        unpaid=unpaid
    )

@app.route('/customers')
def customers():
    conn = get_db_connection()
    data = conn.execute('SELECT * FROM customers').fetchall()
    conn.close()
    return render_template('customers.html', customers=data)

@app.route('/add_customer', methods=('GET','POST'))
def add_customer():
    if request.method == 'POST':
        name = request.form['name']
        address = request.form['address']
        phone = request.form['phone']

        conn = get_db_connection()
        conn.execute('INSERT INTO customers (name,address,phone) VALUES (?,?,?)',
                     (name,address,phone))
        conn.commit()
        conn.close()
        return redirect('/customers')

    return render_template('add_customer.html')

@app.route('/visits')
def visits():
    conn = get_db_connection()
    visits = conn.execute('''
        SELECT visits.*, customers.name 
        FROM visits 
        JOIN customers ON visits.customer_id = customers.id
    ''').fetchall()
    conn.close()
    return render_template('visits.html', visits=visits)

@app.route('/add_visit', methods=('GET','POST'))
def add_visit():
    conn = get_db_connection()
    customers = conn.execute('SELECT * FROM customers').fetchall()

    if request.method == 'POST':
        customer_id = request.form['customer_id']
        service_type = request.form['service_type']
        amount = request.form['amount']
        paid = request.form['paid']

        conn.execute('INSERT INTO visits (customer_id,date,service_type,amount,paid) VALUES (?,?,?,?,?)',
                     (customer_id, datetime.now(), service_type, amount, paid))
        conn.commit()
        conn.close()
        return redirect('/visits')

    conn.close()
    return render_template('add_visit.html', customers=customers)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)