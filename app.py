from flask import Flask, render_template, request, redirect, session
from flask_mysqldb import MySQL
import bcrypt

app = Flask(__name__)
app.secret_key = 'mysecretkey'

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'auth_system'
app.config['MYSQL_PORT'] = 333

mysql = MySQL(app)

# Home Route
@app.route('/')
def home():
    return "Welcome to Authentication System"

# Register Route
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        # Password Hashing
        hashed_password = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        )

        cursor = mysql.connection.cursor()

        query = """
        INSERT INTO users(name, email, password)
        VALUES(%s, %s, %s)
        """

        cursor.execute(query, (
            name,
            email,
            hashed_password
        ))

        mysql.connection.commit()
        cursor.close()

        return "User Registered Successfully!"

    return render_template('register.html')

    
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cursor = mysql.connection.cursor()

        query = "SELECT * FROM users WHERE email=%s"

        cursor.execute(query, (email,))
        user = cursor.fetchone()

        cursor.close()

        if user:
            stored_password = user[3]

            if bcrypt.checkpw(
                password.encode('utf-8'),
                stored_password.encode('utf-8')
            ):

                session['user_id'] = user[0]
                session['user_name'] = user[1]

                return redirect('/dashboard')

        return "Invalid Email or Password"

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():

    if 'user_id' in session:
        return render_template(
            'dashboard.html',
            name=session['user_name']
        )

    return redirect('/login')

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)
