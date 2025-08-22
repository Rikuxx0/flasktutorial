from flask import Flask, request, render_template_string, redirect, url_for, flash, send_from_directory
import sqlite3
import os
import subprocess
import tempfile

app = Flask(__name__)
app.secret_key = 'super_secret_key_123'  # ハードコードされた秘密鍵

# 危険なデータベース初期化（SQLインジェクションの例）
def init_db():
    conn = sqlite3.connect('vulnerable.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, username TEXT, password TEXT, email TEXT)''')
    c.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'admin123', 'admin@example.com')")
    conn.commit()
    conn.close()

# 危険なSQLクエリ（SQLインジェクション脆弱性）
def get_user_by_username(username):
    conn = sqlite3.connect('vulnerable.db')
    c = conn.cursor()
    # 危険：ユーザー入力を直接SQLクエリに挿入
    query = f"SELECT * FROM users WHERE username = '{username}'"
    c.execute(query)
    user = c.fetchone()
    conn.close()
    return user

# 危険なファイル読み込み（ディレクトリトラバーサル脆弱性）
def read_file_content(filepath):
    try:
        # 危険：パスの検証なしでファイルを読み込み
        with open(filepath, 'r') as f:
            return f.read()
    except:
        return "ファイルが見つかりません"

# 危険なコマンド実行（コマンドインジェクション脆弱性）
def execute_command(command):
    try:
        # 危険：ユーザー入力を直接コマンドとして実行
        result = subprocess.check_output(command, shell=True, text=True)
        return result
    except Exception as e:
        return f"エラー: {str(e)}"

@app.route("/")
def index():
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <title>危険なWebサイト</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .container { max-width: 800px; margin: 0 auto; }
                .warning { background: #ffebee; border: 1px solid #f44336; padding: 15px; margin: 20px 0; border-radius: 5px; }
                .form-group { margin: 15px 0; }
                input, textarea { width: 100%; padding: 8px; margin: 5px 0; }
                button { background: #f44336; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }
                .result { background: #f5f5f5; padding: 15px; margin: 15px 0; border-radius: 5px; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>⚠️ セキュリティリスクを含む危険なWebサイト</h1>
                <div class="warning">
                    <strong>警告：</strong>このサイトは学習目的で作成されたもので、実際の運用には適していません。
                    セキュリティリスクが多数含まれています。
                </div>
                
                <h2>🔍 ユーザー検索（SQLインジェクション脆弱性）</h2>
                <form method="POST" action="/search">
                    <div class="form-group">
                        <label>ユーザー名:</label>
                        <input type="text" name="username" placeholder="例: admin' OR '1'='1">
                    </div>
                    <button type="submit">検索</button>
                </form>
                
                <h2>📝 メッセージ投稿（XSS脆弱性）</h2>
                <form method="POST" action="/post">
                    <div class="form-group">
                        <label>名前:</label>
                        <input type="text" name="name" placeholder="例: <script>alert('XSS')</script>">
                    </div>
                    <div class="form-group">
                        <label>メッセージ:</label>
                        <textarea name="message" rows="4" placeholder="例: <img src=x onerror=alert('XSS')>"></textarea>
                    </div>
                    <button type="submit">投稿</button>
                </form>
                
                <h2>📁 ファイル読み込み（ディレクトリトラバーサル脆弱性）</h2>
                <form method="POST" action="/readfile">
                    <div class="form-group">
                        <label>ファイルパス:</label>
                        <input type="text" name="filepath" placeholder="例: ../../../etc/passwd">
                    </div>
                    <button type="submit">読み込み</button>
                </form>
                
                <h2>💻 コマンド実行（コマンドインジェクション脆弱性）</h2>
                <form method="POST" action="/execute">
                    <div class="form-group">
                        <label>コマンド:</label>
                        <input type="text" name="command" placeholder="例: ls -la; cat /etc/passwd">
                    </div>
                    <button type="submit">実行</button>
                </form>
                
                <h2>📤 ファイルアップロード（危険なファイルアップロード）</h2>
                <form method="POST" action="/upload" enctype="multipart/form-data">
                    <div class="form-group">
                        <label>ファイル:</label>
                        <input type="file" name="file">
                    </div>
                    <button type="submit">アップロード</button>
                </form>
                
                <h2>🔐 管理パネル（認証なし）</h2>
                <a href="/admin" style="color: #f44336;">管理パネルへ</a>
                
                <h2>📊 投稿されたメッセージ</h2>
                <div id="messages">
                    {% for msg in messages %}
                    <div class="result">
                        <strong>{{ msg.name }}</strong>: {{ msg.message | safe }}
                    </div>
                    {% endfor %}
                </div>
            </div>
        </body>
        </html>
    ''')

# グローバル変数でメッセージを保存（セッション管理なし）
messages = []

@app.route("/search", methods=["POST"])
def search_user():
    username = request.form.get('username', '')
    user = get_user_by_username(username)
    
    if user:
        result = f"ユーザーが見つかりました: ID={user[0]}, ユーザー名={user[1]}, パスワード={user[2]}, メール={user[3]}"
    else:
        result = "ユーザーが見つかりませんでした"
    
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head><title>検索結果</title></head>
        <body>
            <h1>検索結果</h1>
            <p>{{ result }}</p>
            <a href="/">戻る</a>
        </body>
        </html>
    ''', result=result)

@app.route("/post", methods=["POST"])
def post_message():
    name = request.form.get('name', '')
    message = request.form.get('message', '')
    
    # 危険：XSS脆弱性 - ユーザー入力をそのまま保存・表示
    messages.append({'name': name, 'message': message})
    
    flash('メッセージが投稿されました')
    return redirect(url_for('index'))

@app.route("/readfile", methods=["POST"])
def read_file():
    filepath = request.form.get('filepath', '')
    content = read_file_content(filepath)
    
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head><title>ファイル内容</title></head>
        <body>
            <h1>ファイル内容</h1>
            <pre>{{ content }}</pre>
            <a href="/">戻る</a>
        </body>
        </html>
    ''', content=content)

@app.route("/execute", methods=["POST"])
def execute():
    command = request.form.get('command', '')
    result = execute_command(command)
    
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head><title>コマンド実行結果</title></head>
        <body>
            <h1>コマンド実行結果</h1>
            <pre>{{ result }}</pre>
            <a href="/">戻る</a>
        </body>
        </html>
    ''', result=result)

@app.route("/upload", methods=["POST"])
def upload_file():
    if 'file' not in request.files:
        return 'ファイルが選択されていません'
    
    file = request.files['file']
    if file.filename == '':
        return 'ファイルが選択されていません'
    
    # 危険：ファイルの検証なしでアップロード
    filename = file.filename
    filepath = os.path.join(tempfile.gettempdir(), filename)
    file.save(filepath)
    
    return f'ファイル {filename} がアップロードされました: {filepath}'

@app.route("/admin")
def admin_panel():
    # 危険：認証なしで管理機能にアクセス可能
    return render_template_string('''
        <!DOCTYPE html>
        <html>
        <head><title>管理パネル</title></head>
        <body>
            <h1>🔐 管理パネル</h1>
            <p><strong>警告：</strong>このページは認証なしでアクセス可能です！</p>
            
            <h2>データベース操作</h2>
            <form method="POST" action="/admin/delete_user">
                <input type="text" name="user_id" placeholder="削除するユーザーID">
                <button type="submit">ユーザー削除</button>
            </form>
            
            <h2>システム情報</h2>
            <p>現在のディレクトリ: {{ current_dir }}</p>
            <p>環境変数: {{ env_vars }}</p>
            
            <a href="/">戻る</a>
        </body>
        </html>
    ''', current_dir=os.getcwd(), env_vars=str(os.environ))

@app.route("/admin/delete_user", methods=["POST"])
def delete_user():
    user_id = request.form.get('user_id', '')
    
    # 危険：認証なしでユーザー削除可能
    conn = sqlite3.connect('vulnerable.db')
    c = conn.cursor()
    c.execute(f"DELETE FROM users WHERE id = {user_id}")
    conn.commit()
    conn.close()
    
    return f'ユーザーID {user_id} が削除されました'

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)