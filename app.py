from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_cors import CORS
from sqlalchemy import create_engine, text
import re
import os
import urllib.parse
import google.generativeai as genai
import pymysql

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
CORS(app)

# ✅ Database Connection Management
def create_db_engine(host, port, username, password, database=None):
    """Create a database engine with the given credentials"""
    # URL encode the password to handle special characters
    encoded_password = urllib.parse.quote_plus(password)
    encoded_username = urllib.parse.quote_plus(username)
    
    if database:
        connection_string = f"mysql+pymysql://{encoded_username}:{encoded_password}@{host}:{port}/{database}"
    else:
        connection_string = f"mysql+pymysql://{encoded_username}:{encoded_password}@{host}:{port}"
    return create_engine(connection_string)

def test_db_connection(host, port, username, password):
    """Test database connection and return available databases"""
    try:
        print(f"DEBUG: Testing connection to mysql+pymysql://{username}:***@{host}:{port}")
        engine = create_db_engine(host, port, username, password)
        with engine.connect() as conn:
            # Test connection
            conn.execute(text("SELECT 1"))
            print("DEBUG: Connection test successful")
            # Get available databases
            result = conn.execute(text("SHOW DATABASES"))
            databases = [row[0] for row in result if row[0] not in ['information_schema', 'performance_schema', 'mysql', 'sys']]
            print(f"DEBUG: Found {len(databases)} databases: {databases}")
            return True, databases
    except Exception as e:
        print(f"DEBUG: Connection failed with exception: {type(e).__name__}: {str(e)}")
        return False, str(e)

def get_current_db_engine():
    """Get the current database engine from session"""
    if not all(key in session for key in ['db_host', 'db_port', 'db_username', 'db_password', 'db_name']):
        return None
    return create_db_engine(
        session['db_host'], 
        session['db_port'], 
        session['db_username'], 
        session['db_password'], 
        session['db_name']
    )

# ✅ Google Gemini API Setup
GEMINI_API_KEY = "AIzaSyBEf9Eiuk8t8iZL77mvH-X7joe2zr2Ersc"  # Your Gemini API key
if not GEMINI_API_KEY or GEMINI_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
    print("❌ Warning: GEMINI_API_KEY not set! Please set your Gemini API key.")
else:
    genai.configure(api_key=GEMINI_API_KEY)
    print("✅ Gemini API configured successfully!")

# ✅ Database Schema Functions
def get_database_schema(db_engine):
    """Get the complete database schema including tables, columns, and relationships"""
    try:
        with db_engine.connect() as conn:
            # Get all tables
            tables_result = conn.execute(text("SHOW TABLES"))
            tables = [row[0] for row in tables_result]
            
            schema_info = {
                'tables': {},
                'relationships': []
            }
            
            # Get table structures
            for table in tables:
                columns_result = conn.execute(text(f"DESCRIBE `{table}`"))
                columns = []
                for row in columns_result:
                    columns.append({
                        'name': row[0],
                        'type': row[1],
                        'null': row[2],
                        'key': row[3],
                        'default': row[4],
                        'extra': row[5]
                    })
                schema_info['tables'][table] = columns
            
            # Get foreign key relationships
            for table in tables:
                fk_result = conn.execute(text(f"""
                    SELECT 
                        COLUMN_NAME,
                        REFERENCED_TABLE_NAME,
                        REFERENCED_COLUMN_NAME
                    FROM information_schema.KEY_COLUMN_USAGE 
                    WHERE TABLE_SCHEMA = DATABASE() 
                    AND TABLE_NAME = '{table}' 
                    AND REFERENCED_TABLE_NAME IS NOT NULL
                """))
                
                for row in fk_result:
                    schema_info['relationships'].append({
                        'table': table,
                        'column': row[0],
                        'referenced_table': row[1],
                        'referenced_column': row[2]
                    })
            
            return schema_info
    except Exception as e:
        print(f"Error getting database schema: {e}")
        return None

def format_schema_for_prompt(schema_info):
    """Format database schema for the AI prompt"""
    if not schema_info:
        return "Database schema information not available."
    
    schema_text = "Database Schema:\n"
    
    # Add table information
    for table_name, columns in schema_info['tables'].items():
        schema_text += f"\n- {table_name}(" + ", ".join([col['name'] for col in columns]) + ")"
        
        # Add column details
        for col in columns:
            key_info = f" ({col['key']})" if col['key'] else ""
            schema_text += f"\n  - {col['name']}: {col['type']}{key_info}"
    
    # Add relationships
    if schema_info['relationships']:
        schema_text += "\n\nRelationships:"
        for rel in schema_info['relationships']:
            schema_text += f"\n- {rel['table']}.{rel['column']} → {rel['referenced_table']}.{rel['referenced_column']}"
    
    return schema_text

# ✅ Gemini Query Function
def gemini_generate_sql(prompt, schema_info):
    """Generate SQL using Google Gemini API with dynamic schema"""
    try:
        model = genai.GenerativeModel('models/gemini-2.5-flash')
        
        schema_text = format_schema_for_prompt(schema_info)
        
        system_prompt = f"""
You are a MySQL SQL query generator. Use the following database schema to generate accurate SQL queries.

{schema_text}

Instructions:
1. Generate ONLY the SQL query based on the user's natural language request
2. Use proper JOINs when querying multiple tables
3. Follow MySQL syntax and best practices
4. Output the SQL query inside triple backticks like this: ```sql
SELECT * FROM table_name;
```
5. Do not include any explanations or additional text outside the code block
6. If the request is unclear or ambiguous, make reasonable assumptions based on the schema
        """
        
        full_prompt = f"{system_prompt}\n\nUser Request: {prompt}"
        
        response = model.generate_content(
            full_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.2,
                max_output_tokens=500,
            )
        )
        
        return response.text.strip()
        
    except Exception as e:
        return f"-- Error: Gemini API error: {str(e)}"

# ✅ SQL Extractor (Supports ```sql ``` blocks)
def extract_sql_query(text):
    sql_block = re.search(r'```(?:sql)?\s*(.*?)\s*```', text, re.DOTALL | re.IGNORECASE)
    if sql_block:
        return sql_block.group(1).strip()
    sql_line = re.search(r'^\s*(SELECT|SHOW|INSERT|UPDATE|DELETE|CREATE|WITH)\b.*', text, re.IGNORECASE | re.MULTILINE)
    return sql_line.group(0).strip() if sql_line else "-- Error: No valid SQL found."

# ✅ Routes
@app.route('/db-test')
def db_test():
    db_engine = get_current_db_engine()
    if not db_engine:
        return "❌ No database connected. Please connect to a database first."
    
    try:
        with db_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return f"✅ Database connection is OK (Connected to: {session.get('db_name', 'Unknown')})"
    except Exception as e:
        return f"❌ Database connection failed: {e}"

@app.route('/db-status')
def db_status():
    """Get current database connection status as JSON"""
    if not all(key in session for key in ['db_host', 'db_port', 'db_username', 'db_name']):
        return jsonify({
            "connected": False,
            "message": "No database connected"
        })
    
    try:
        db_engine = get_current_db_engine()
        with db_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        
        return jsonify({
            "connected": True,
            "host": session.get('db_host'),
            "port": session.get('db_port'),
            "username": session.get('db_username'),
            "database": session.get('db_name'),
            "message": f"Connected to {session.get('db_name')} on {session.get('db_host')}:{session.get('db_port')}"
        })
    except Exception as e:
        return jsonify({
            "connected": False,
            "message": f"Connection failed: {str(e)}"
        })

@app.route('/set-gemini-key', methods=['POST'])
def set_gemini_key():
    """Set Gemini API key"""
    data = request.get_json()
    api_key = data.get('api_key', '').strip()
    
    if not api_key:
        return jsonify({"success": False, "message": "API key is required"})
    
    try:
        # Update the global API key
        global GEMINI_API_KEY
        GEMINI_API_KEY = api_key
        genai.configure(api_key=api_key)
        
        # Test the API key
        model = genai.GenerativeModel('models/gemini-2.5-flash')
        test_response = model.generate_content("Test")
        
        return jsonify({"success": True, "message": "Gemini API key set successfully"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Invalid API key: {str(e)}"})

@app.route('/api-key-status')
def api_key_status():
    """Check if Gemini API key is configured"""
    if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_GEMINI_API_KEY_HERE":
        return jsonify({"configured": True, "message": "Gemini API key is configured"})
    else:
        return jsonify({"configured": False, "message": "Gemini API key not configured"})

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/set-api-key')
def set_api_key():
    """Display API key configuration page"""
    return render_template('set_api_key.html')

@app.route('/test-gemini')
def test_gemini():
    """Test Gemini API connection"""
    if GEMINI_API_KEY == "YOUR_GEMINI_API_KEY_HERE" or not GEMINI_API_KEY:
        return jsonify({"success": False, "message": "Gemini API key not configured"})
    
    try:
        model = genai.GenerativeModel('models/gemini-2.5-flash')
        response = model.generate_content("Generate a simple SQL query to select all records from a table called 'users'")
        return jsonify({
            "success": True, 
            "message": "Gemini API is working correctly",
            "test_response": response.text[:200] + "..." if len(response.text) > 200 else response.text
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Gemini API test failed: {str(e)}"})

@app.route('/connect-db', methods=['GET', 'POST'])
def connect_db():
    if request.method == 'POST':
        host = request.form.get('host', 'localhost')
        port = request.form.get('port', '3306')
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Debug logging
        print(f"DEBUG: Received connection parameters:")
        print(f"  Host: '{host}'")
        print(f"  Port: '{port}'")
        print(f"  Username: '{username}'")
        print(f"  Password: {'*' * len(password) if password else 'None'}")
        
        if not all([host, port, username, password]):
            flash('All fields are required', 'error')
            return render_template('connect_db.html')
        
        try:
            port = int(port)
        except ValueError:
            flash('Port must be a valid number', 'error')
            return render_template('connect_db.html')

        print(f"DEBUG: Creating connection string for mysql+pymysql://{username}:***@{host}:{port}")
        success, result = test_db_connection(host, port, username, password)
        
        if success:
            # Store connection info in session
            session['db_host'] = host
            session['db_port'] = port
            session['db_username'] = username
            session['db_password'] = password
            session['available_databases'] = result
            
            flash(f'Successfully connected to {host}:{port}', 'success')
            return redirect(url_for('select_db'))
        else:
            print(f"DEBUG: Connection failed with error: {result}")
            flash(f'Connection failed: {result}', 'error')
            return render_template('connect_db.html')
    
    return render_template('connect_db.html')

@app.route('/select-db', methods=['GET', 'POST'])
def select_db():
    if 'available_databases' not in session:
        flash('Please connect to a database first', 'error')
        return redirect(url_for('connect_db'))
    
    if request.method == 'POST':
        selected_db = request.form.get('selected_database')
        if not selected_db:
            flash('Please select a database', 'error')
            return render_template('select_db.html', databases=session['available_databases'])
        
        # Test connection to selected database
        try:
            engine = create_db_engine(
                session['db_host'], 
                session['db_port'], 
                session['db_username'], 
                session['db_password'], 
                selected_db
            )
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            
            # Store selected database in session
            session['db_name'] = selected_db
            
            flash(f'Successfully connected to database: {selected_db}', 'success')
            return redirect(url_for('chat'))
            
        except Exception as e:
            flash(f'Failed to connect to database {selected_db}: {str(e)}', 'error')
            return render_template('select_db.html', databases=session['available_databases'])
    
    return render_template('select_db.html', databases=session['available_databases'])

@app.route('/disconnect-db')
def disconnect_db():
    """Disconnect from current database"""
    db_keys = ['db_host', 'db_port', 'db_username', 'db_password', 'db_name', 'available_databases']
    for key in db_keys:
        session.pop(key, None)
    flash('Disconnected from database', 'info')
    return redirect(url_for('connect_db'))

@app.route('/chat')
def chat():
    role = session.get('role')
    return render_template('chatbot.html', role=role)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        role = request.form.get('role')
        session['username'] = username
        session['role'] = role
        return redirect(url_for('chat'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('index'))

@app.route('/ask-query', methods=['POST'])
def ask_query():
    data = request.get_json()
    question = data.get('question', '').strip()

    if not question:
        return jsonify({
            "sql_query": "-- Error: No question provided.",
            "chart_type": None,
            "chart_data": {"labels": [], "data": []},
            "table_data": [],
            "error": "Question is required."
        })

    # Check if database is connected
    db_engine = get_current_db_engine()
    if not db_engine:
        return jsonify({
            "sql_query": "-- Error: No database connected.",
            "chart_type": None,
            "chart_data": {"labels": [], "data": []},
            "table_data": [],
            "error": "Please connect to a database first."
        })

    # Get database schema for dynamic SQL generation
    schema_info = get_database_schema(db_engine)
    generated_sql = gemini_generate_sql(question, schema_info)
    extracted_sql = extract_sql_query(generated_sql)

    print("Prompt:", question)
    print("Groq Output:", generated_sql)
    print("Extracted SQL:", extracted_sql)

    if extracted_sql.startswith("-- Error"):
        return jsonify({
            "sql_query": extracted_sql,
            "chart_type": None,
            "chart_data": {"labels": [], "data": []},
            "table_data": [],
            "error": extracted_sql
        })

    try:
        with db_engine.connect() as conn:
            result = conn.execute(text(extracted_sql))
            rows = [dict(row._mapping) for row in result]

        labels = []
        data_points = []
        chart_type = None

        if rows:
            headers = list(rows[0].keys())
            first_col = headers[0]
            second_col = headers[1] if len(headers) > 1 else None

            try:
                data_points = [float(row[second_col]) for row in rows]
                labels = [str(row[first_col]) for row in rows]
                chart_type = "bar"
            except Exception:
                labels = [str(row[first_col]) for row in rows]
                data_points = [1 for _ in rows]  # count bars
                chart_type = "bar"

        return jsonify({
            "sql_query": extracted_sql,
            "chart_type": chart_type,
            "chart_data": {"labels": labels, "data": data_points},
            "table_data": rows,
            "error": None
        })

    except Exception as e:
        return jsonify({
            "sql_query": extracted_sql,
            "chart_type": None,
            "chart_data": {"labels": [], "data": []},
            "table_data": [],
            "error": f"SQL Execution Error: {str(e)}"
        })

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == "admin" and password == "admin123":
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid credentials", "danger")
            return render_template('admin.html')
    return render_template('admin.html')

@app.route("/admin/dashboard", methods=["GET", "POST"])
def admin_dashboard():
    result = error = None

    if request.method == "POST":
        prompt = request.form.get("prompt")
        
        # Check if database is connected
        db_engine = get_current_db_engine()
        if not db_engine:
            error = "Please connect to a database first."
            return render_template("admin_dashboard.html", result=result, error=error)
        
        try:
            # Get database schema for dynamic SQL generation
            schema_info = get_database_schema(db_engine)
            generated_sql = gemini_generate_sql(prompt, schema_info)
            extracted_sql = extract_sql_query(generated_sql)

            with db_engine.connect() as conn:
                conn.execute(text(extracted_sql))

            result = extracted_sql
        except Exception as e:
            error = str(e)

    return render_template("admin_dashboard.html", result=result, error=error)

if __name__ == '__main__':
    app.run(debug=True)