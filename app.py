from flask import Flask, request, render_template_string

app = Flask(__name__)


# Stack
class Stack:
    def __init__(self):
        self.data = []

    def push(self, item):
        self.data.append(item)

    def recent(self):
        return self.data[::-1]


# Login System
class LoginTracker:
    def __init__(self):
        self.users = {
            "admin": "1234",
            "user": "pass"
        }

        self.stack = Stack()
        self.failed = {}
        self.locked = []

    def login(self, username, password):

        # Account already locked
        if username in self.locked:
            return "locked"

        # Correct login
        if username in self.users and self.users[username] == password:
            self.failed[username] = 0
            self.stack.push(username + " - SUCCESS")
            return "success"

        # Wrong password
        self.failed[username] = self.failed.get(username, 0) + 1
        self.stack.push(username + " - FAILED")

        # Lock after 3 failures
        if self.failed[username] >= 3:
            self.locked.append(username)
            return "locked"

        return "failed"


tracker = LoginTracker()


# Simple webpage
HTML = """
<!DOCTYPE html>
<html>

<head>
    <title>Login Tracker</title>

    <style>
        body {
            font-family: Arial;
            background: #1e1e1e;
            color: white;
            text-align: center;
        }

        .box {
            width: 400px;
            margin: 50px auto;
            padding: 30px;
            background: #292929;
            border-radius: 10px;
        }

        h1 {
            color: #00ff90;
        }

        input {
            padding: 10px;
            margin: 5px;
            width: 80%;
        }

        button {
            padding: 10px 25px;
            margin: 10px;
        }

        .log {
            background: black;
            color: #00ff90;
            padding: 15px;
            text-align: left;
        }
    </style>
</head>

<body>

<div class="box">

    <h1>Cybersecurity Login Tracker</h1>

    <p>Stack (LIFO)</p>

    <form method="POST">

        <input type="text" name="username"
               placeholder="Username">

        <br>

        <input type="password" name="password"
               placeholder="Password">

        <br>

        <button type="submit">Login</button>

    </form>

    <h3>{{ message }}</h3>

    <h3>Recent Login Attempts</h3>

    <div class="log">
        {% for item in attempts %}
            {{ item }}<br>
        {% endfor %}
    </div>

</div>

</body>
</html>
"""


# Login page
@app.route("/", methods=["GET", "POST"])
def home():

    message = ""

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "" or password == "":
            message = "Enter username and password."

        else:
            result = tracker.login(username, password)

            if result == "success":
                message = "Login Successful!"

            elif result == "failed":
                message = "Wrong username or password."

            else:
                message = "Account Locked!"


    return render_template_string(
        HTML,
        message=message,
        attempts=tracker.stack.recent()
    )

if __name__ == "__main__":
    import os

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
