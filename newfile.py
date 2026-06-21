from flask import Flask, request, render_template_string, redirect, session
import sqlite3
from functools import wraps
import random

app = Flask(__name__)
app.secret_key = "freelino_secret"


# -------- DATABASE --------

def db():
    return sqlite3.connect("freelino.db")


def init_db():

    conn=db()
    c=conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS projects(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    description TEXT,
    price INTEGER
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS messages(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender TEXT,
    text TEXT
    )
    """)


    c.execute("SELECT COUNT(*) FROM projects")
    count=c.fetchone()[0]


    if count==0:

        samples=[
        "طراحی سایت فروشگاهی",
        "ساخت ربات تلگرام",
        "طراحی لوگو",
        "برنامه نویسی پایتون",
        "ساخت اپ موبایل",
        "طراحی UI",
        "ویرایش ویدیو",
        "تولید محتوا"
        ]

        for i in range(100):

            c.execute(
            "INSERT INTO projects(title,description,price) VALUES(?,?,?)",
            (
            random.choice(samples),
            "پروژه آزمایشی برای تست Freelino",
            random.randint(300000,5000000)
            )
            )


    conn.commit()
    conn.close()


init_db()



# -------- ADMIN --------

def admin(f):

    @wraps(f)
    def x(*a,**k):

        if not session.get("admin"):
            return redirect("/admin/login")

        return f(*a,**k)

    return x



# -------- DESIGN --------


template="""

<!DOCTYPE html>

<html lang="fa">

<head>

<meta charset="UTF-8">

<meta name="viewport" content="width=device-width">

<title>Freelino</title>


<style>

*{
box-sizing:border-box;
}


body{

margin:0;
font-family:tahoma;
background:#f5f7ff;
direction:rtl;

}



.header{

background:linear-gradient(135deg,#6d28d9,#2563eb);
color:white;
padding:20px;
text-align:center;

}



.nav{

display:flex;
justify-content:center;
gap:10px;
padding:15px;
flex-wrap:wrap;

}


.nav a{

background:white;
padding:10px 20px;
border-radius:20px;
text-decoration:none;
color:#111;
box-shadow:0 5px 15px #ddd;

}



.layout{

display:grid;
grid-template-columns:1fr 2fr 1fr;
gap:15px;
padding:15px;

}



.box{

background:white;
border-radius:20px;
padding:15px;
box-shadow:0 8px 25px #ddd;

}



.project{

border:1px solid #eee;
border-radius:15px;
padding:15px;
margin:10px 0;

}



.price{

color:#16a34a;
font-weight:bold;

}



button,input{

padding:10px;
border-radius:12px;
border:1px solid #ddd;
width:100%;

}


button{

background:#2563eb;
color:white;
cursor:pointer;

}



@media(max-width:800px){

.layout{

grid-template-columns:1fr;

}

}

</style>


</head>


<body>


<div class="header">

<h1>🚀 Freelino</h1>

<p>بازار کار آنلاین</p>

</div>



<div class="nav">

<a href="/">خانه</a>

<a href="/payment">💳 پرداخت</a>

<a href="/admin/login">🛠 مدیریت</a>

</div>



<div class="layout">


<div class="box">

<h3>🔎 جستجو</h3>

<form>

<input name="q" placeholder="جستجو">

<button>
بگرد
</button>

</form>

</div>



<div class="box">

<h2>📌 پروژه‌ها</h2>

{{projects|safe}}

</div>



<div class="box">

<h3>💬 پیام‌ها</h3>

{{messages|safe}}

</div>



</div>



</body>

</html>

"""





@app.route("/")
def home():


    q=request.args.get("q","")


    conn=db()
    c=conn.cursor()


    if q:

        c.execute(
        "SELECT * FROM projects WHERE title LIKE ?",
        ("%"+q+"%",)
        )

    else:

        c.execute("SELECT * FROM projects")


    projects=c.fetchall()



    c.execute("SELECT * FROM messages")

    messages=c.fetchall()


    conn.close()



    ph=""


    for p in projects:

        ph+=f"""

        <div class="project">

        <h3>{p[1]}</h3>

        <p>{p[2]}</p>

        <div class="price">
        💰 {p[3]} تومان
        </div>


        <form action="/chat" method="POST">

        <input name="text"
        placeholder="پیام به کارفرما">


        <button>
        ارسال پیشنهاد
        </button>


        </form>


        </div>

        """



    mh=""


    for m in messages:

        mh+=f"""

        <div class="project">

        {m[2]}

        </div>

        """



    return render_template_string(
    template,
    projects=ph,
    messages=mh
    )






@app.route("/chat",methods=["POST"])
def chat():

    conn=db()
    c=conn.cursor()


    c.execute(
    "INSERT INTO messages(sender,text) VALUES(?,?)",
    ("کاربر",request.form["text"])
    )


    conn.commit()
    conn.close()


    return redirect("/")





@app.route("/payment")
def payment():

    return """

    <h1>💳 درگاه پرداخت آزمایشی</h1>

    <h2>انتخاب اشتراک</h2>

    <p>پلن طلایی: 250000 تومان</p>

    <button>
    پرداخت آزمایشی
    </button>

    """





@app.route("/admin/login",methods=["GET","POST"])
def login():


    if request.method=="POST":

        if request.form["u"]=="admin" and request.form["p"]=="1234":

            session["admin"]=True

            return redirect("/admin")


    return """

    <form method="POST">

    <input name=u placeholder=admin>

    <input name=p placeholder=1234>

    <button>ورود</button>

    </form>

    """





@app.route("/admin")
@admin
def panel():

    return """

    <h1>🛠 پنل مدیریت</h1>

    سایت آماده مدیریت است

    """





if __name__=="__main__":

    app.run(
    host="0.0.0.0",
    port=5000,
    debug=False,
    use_reloader=False
    )