import os
from flask import Flask, render_template, request, g
import sqlite3

DBFILE='todo.sqlite'

app = Flask(__name__)

def init_db():
    with app.app_context():
        db = connect_db()
        with app.open_resource('schema.sql', mode='r') as f:
            db.cursor().executescript(f.read())
        db.commit()
        db.close()

# データベースに接続する関数
def connect_db():
    # SQLiteデータベースに接続
    conn = sqlite3.connect(DBFILE)
    return conn

# before_requestフックでリクエストごとに接続を確立
@app.before_request
def before_request():
    # データベース接続を作成し、gオブジェクトに保存
    g.db = connect_db()

# teardown_requestフックでリクエスト終了時に接続を切断
@app.teardown_request
def teardown_request(exception):
    # 接続がある場合は切断
    db = getattr(g, 'db', None)
    if db is not None:
        db.close()


# データベースファイルを開く
# with app.app_context():
#     before_request()

#     query_create_table='''
#         CREATE TABLE IF NOT EXISTS task(
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         title TEXT NOT NULL,
#         done BOOLEAN
#         )
#         '''
    
#     cur=g.db.cursor()
#     cur.execute(query_create_table)        
#     g.db.commit()
#     teardown_request(exception=None)

with app.app_context():
#    before_request()
    init_db()
#    teardown_request(exception=None)

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/create', methods=['GET'])
def form_create():
    query_list_task='''
        SELECT id,title,done FROM task
    '''
    
    cur=g.db.cursor()
    cur.execute(query_list_task)
    tasks=cur.fetchall()
    list_html="<table>"
    list_html+="<tr><th></th><th>ID</th><th>Title</th><th>Done</th></tr>"
    for task in tasks:
        list_html+="<tr><td><input type='checkbox' value='" +str(task[2]==1) + "'/></td><td>"+str(task[0]) + "</td><td>" +task[1] + "</td><td>"+ str(task[2]) + "</td></tr>"
    list_html+="</table>"
    return render_template('create.html',
        title="Create a ToDo Item",
        message="",
        table=list_html
    )

@app.route('/create', methods=['POST'])
def respond_create():
    posted_title=request.form['title']
    
    query_create_task='''
    INSERT INTO task (title,done) VALUES (?,?)
    '''
    
    cur=g.db.cursor()
    cur.execute(query_create_task,(posted_title,False))
    g.db.commit()    
    
    query_list_task='''
        SELECT id,title,done FROM task
    '''
    
    cur=g.db.cursor()
    cur.execute(query_list_task)
    tasks=cur.fetchall()
    list_html="<table>"
    list_html+="<tr><th>ID</th><th>Title</th><th>Done</th></tr>"
    for task in tasks:
        list_html+="<tr><td><input type='checkbox' value='" +str(task[2]==1) + "'/></td><td>"+str(task[0]) + "</td><td>" +task[1] + "</td><td>"+ str(task[2]) + "</td></tr>"
    list_html+="</table>"
    message=posted_title + " Created"

    return render_template('create.html',
        title="Result of Creating a ToDo Item",
        message=message,
        table=list_html
    )
    
@app.route('/read', methods=['GET'])
def read():  
    return render_template('read.html',
        record=""
    )

@app.route('/read', methods=['POST'])
def respond_read():
    posted_id = request.form['id']
    
    query_read_task = '''
    SELECT id, lectureName, taskName, deadLine, memo, classification, isSubmitted, createdAt 
    FROM task WHERE id = ?
    '''
    
    cur = g.db.cursor()
    cur.execute(query_read_task, [posted_id])
    tasks = cur.fetchall()
    
    if tasks:
        list_html = "<table border='1'>"
        list_html += "<tr><th>ID</th><th>講義名</th><th>課題名</th><th>締め切り</th><th>メモ</th><th>科目区分</th><th>提出済</th><th>作成日時</th><th>操作</th></tr>"
        
        for task in tasks:
            memo_val = task[4] if task[4] is not None else ""
            
            list_html += "<tr>"
            list_html += "<form method='POST' action='/update'>"
            list_html += f"<td>{task[0]}<input type='hidden' name='id' value='{task[0]}'/></td>"
            list_html += f"<td><input type='text' name='lectureName' required value='{task[1]}'/></td>"
            list_html += f"<td><input type='text' name='taskName' required value='{task[2]}'/></td>"
            list_html += f"<td><input type='text' name='deadLine' required value='{task[3]}'/></td>"
            list_html += f"<td><input type='text' name='memo' value='{memo_val}'/></td>"
            list_html += f"<td><input type='text' name='classification' required value='{task[5]}'/></td>"
            list_html += f"<td><input type='text' name='isSubmitted' required value='{task[6]}'/></td>"
            list_html += f"<td>{task[7]}</td>"
            list_html += "<td><input type='submit' value='edit'/></form>"
            list_html += f"<form method='POST' action='/delete' style='display:inline;'><input type='hidden' name='id' value='{task[0]}'/><input type='submit' value='Delete'/></form></td>"
            list_html += "</tr>"
            
        list_html += "</table>"
    else:
        list_html = "No record found"
    
    return render_template('read.html',
        record=list_html
    )    

@app.route('/update', methods=['GET'])
def update():  
    return render_template('update.html',
        result=""
    )

@app.route('/update/<id>', methods=['POST'])
def respond_update(id):
    posted_id=id
    posted_lectureName=request.form['lectureName']
    posted_taskName=request.form['taskName']
    posted_deadLine=request.form['deadLine']
    posted_memo=request.form['memo']
    posted_classification=request.form['classification']    
    posted_isSubmitted=request.form['isSubmitted']
    
    query_update_task='''
    UPDATE task SET lectureName=?,taskName=?,deadLine=?,memo=?,classification=?,isSubmitted=? where id=?
    '''
    
    cur=g.db.cursor()
    cur.execute(query_update_task,(posted_lectureName,posted_taskName,posted_deadLine,posted_memo,posted_classification,posted_isSubmitted,posted_id))
    g.db.commit()
    
    return render_template('list.html', # 仮置き、listのページのhtmlファイルにする
        # 必要な引数があれば追加
    )
    
    
@app.route('/delete/<id>', methods=['POST'])
def delete(id):  
        posted_id=id
        
        query_delete_task='''
        DELETE FROM assignment where id=?
        '''
        # リンクをpostで呼ぶ形
        cur=g.db.cursor()
        cur.execute(query_delete_task,(posted_id))
        g.db.commit()
        return render_template('list.html',
        )


@app.route('/list', methods=['GET'])
def list():
    query_list_task = '''
    SELECT id, lectureName, taskName, deadLine, memo, classification, isSubmitted, createdAt 
    FROM task
    '''
    
    cur = g.db.cursor()
    cur.execute(query_list_task)
    tasks = cur.fetchall()
    
    list_html = "<table border='1'>"
    list_html += "<tr><th>提出</th><th>ID</th><th>講義名</th><th>課題名</th><th>締め切り</th><th>メモ</th><th>科目区分</th><th>提出状態</th><th>作成日時</th></tr>"
    
    for task in tasks:
        checked = "checked" if task[6] == 1 else ""
        memo_val = task[4] if task[4] is not None else ""
        
        list_html += "<tr>"
        list_html += f"<td><input type='checkbox' {checked} disabled/></td>"
        list_html += f"<td>{task[0]}</td>"
        list_html += f"<td>{task[1]}</td>"
        list_html += f"<td>{task[2]}</td>"
        list_html += f"<td>{task[3]}</td>"
        list_html += f"<td>{memo_val}</td>"
        list_html += f"<td>{task[5]}</td>"
        list_html += f"<td>{task[6]}</td>"
        list_html += f"<td>{task[7]}</td>"
        list_html += "</tr>"
        
    list_html += "</table>"
    
    return render_template('list.html',
        list=list_html
    )

# お約束
if __name__ == '__main__':
    allowed_host='0.0.0.0'
    server_port=3000
    app.debug=True
    app.run(host=allowed_host,port=server_port)