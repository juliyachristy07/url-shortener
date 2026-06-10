
from flask import Flask, request, redirect
import sqlite3
import random
import string

app = Flask(__name__)

# Create Database
conn = sqlite3.connect("urls.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS urls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_url TEXT NOT NULL,
    short_code TEXT UNIQUE NOT NULL
)
""")

conn.commit()
conn.close()


def generate_short_code():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=6))


@app.route('/')
def home():
    return """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>URL Shortener</title>

<style>

*{
margin:0;
padding:0;
box-sizing:border-box;
font-family:'Segoe UI',sans-serif;
}

body{
height:100vh;
display:flex;
justify-content:center;
align-items:center;
background:linear-gradient(-45deg,#4f46e5,#7c3aed,#2563eb,#9333ea);
background-size:400% 400%;
animation:gradient 12s ease infinite;
overflow:hidden;
}

@keyframes gradient{
0%{background-position:0% 50%;}
50%{background-position:100% 50%;}
100%{background-position:0% 50%;}
}

.card{
width:450px;
padding:40px;
border-radius:25px;
background:rgba(255,255,255,0.12);
backdrop-filter:blur(15px);
box-shadow:0 20px 40px rgba(0,0,0,0.25);
text-align:center;
transition:0.5s;
transform-style:preserve-3d;
animation:fadeIn 1s ease;
}

.card:hover{
transform:rotateX(5deg) rotateY(-5deg) translateY(-10px);
box-shadow:0 30px 60px rgba(0,0,0,0.35);
}

@keyframes fadeIn{
from{
opacity:0;
transform:translateY(30px);
}
to{
opacity:1;
transform:translateY(0);
}
}

h1{
color:white;
margin-bottom:10px;
font-size:34px;
}

p{
color:#f3f4f6;
margin-bottom:25px;
}

input{
width:100%;
padding:15px;
border:none;
outline:none;
border-radius:12px;
font-size:15px;
margin-bottom:20px;
transition:0.3s;
}

input:focus{
transform:scale(1.03);
box-shadow:0 0 15px rgba(255,255,255,0.5);
}

button{
width:100%;
padding:15px;
border:none;
border-radius:12px;
background:white;
color:#4f46e5;
font-size:16px;
font-weight:bold;
cursor:pointer;
transition:0.3s;
}

button:hover{
transform:translateY(-4px);
box-shadow:0 10px 25px rgba(255,255,255,0.3);
}

.footer{
margin-top:20px;
font-size:13px;
color:#e5e7eb;
}

</style>
</head>

<body>

<div class="card">

<h1>URL Shortener</h1>

<p>Convert long URLs into short and shareable links.</p>

<form action="/shorten" method="POST">

<input
type="text"
name="url"
placeholder="Enter your long URL"
required>

<button type="submit">
Generate Short URL
</button>

</form>

<div class="footer">
Fast • Secure • Reliable
</div>

</div>

</body>
</html>
"""


@app.route('/shorten', methods=['POST'])
def shorten_url():

    original_url = request.form['url']

    short_code = generate_short_code()

    conn = sqlite3.connect("urls.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO urls (original_url, short_code) VALUES (?, ?)",
        (original_url, short_code)
    )

    conn.commit()
    conn.close()

    short_url = request.host_url + short_code

    return f"""
    <html>
    <body style='font-family:Segoe UI;text-align:center;padding-top:100px;background:#f4f4f4;'>

    <h1>Short URL Generated</h1>

    <a href="{short_url}" style="
    text-decoration:none;
    color:white;
    background:#4f46e5;
    padding:12px 20px;
    border-radius:8px;">
    {short_url}
    </a>

    <br><br>

    <a href="/">Create Another URL</a>

    </body>
    </html>
    """


@app.route('/<short_code>')
def redirect_url(short_code):

    conn = sqlite3.connect("urls.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT original_url FROM urls WHERE short_code=?",
        (short_code,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return redirect(result[0])

    return "<h2>URL Not Found</h2>"


if __name__ == '__main__':
    app.run(debug=True)


