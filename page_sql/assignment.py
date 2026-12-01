import os
from flask import Flask, render_template, request, g
import sqlite3
from datetime import datetime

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

def getTable():
    query_list_task = '''
    SELECT id, lectureName, taskName, deadLine, memo, classification, isSubmitted, createdAt 
    FROM task
    '''
    
    cur = g.db.cursor()
    cur.execute(query_list_task)
    tasks = cur.fetchall()
    
    list_html = "<div class='table-wrapper'><table border='1'>"
    list_html += "<tr><th>提出</th><th>ID</th><th>講義名</th><th>課題名</th><th>締め切り</th><th>メモ</th><th>科目区分</th><th>提出状態</th><th>作成日時</th><th>編集</th><th>削除</th></tr>"
    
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
        list_html += f"<td><form method='GET' action='/update/{task[0]}'><button type='submit'>編集する</button></form></td>"
        list_html += f"<td><form method='POST' action='/delete/{task[0]}'><button type='submit'>削除する</button></form></td>"
        list_html += "</tr>"
        
    list_html += "</table></div>"
    return list_html

@app.route('/', methods=['GET'])
def index():
    list_html=getTable()
    return render_template('index.html',
        message="",
        table=list_html
    )


@app.route('/create', methods=['GET'])
def form_create():
    return render_template('create.html',
        message=""
    )

@app.route('/create', methods=['POST'])
def respond_create():

    posted_lectureName = request.form['lectureName']
    posted_taskName = request.form['taskName']
    posted_deadLine = request.form['deadLine']
    posted_memo = request.form.get('memo', '')
    posted_classification = request.form['classification']


    deadline = datetime.strptime(
        posted_deadLine, '%Y-%m-%dT%H:%M'
    ).strftime('%Y/%m/%d/%H/%M')

    createdAt = datetime.now().strftime('%Y/%m/%d/%H/%M/%S')

    query_create_task = '''
        INSERT INTO task
        (lectureName, taskName, deadLine, memo,
         classification, isSubmitted,createdAt)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    '''

    cur = g.db.cursor()
    cur.execute(query_create_task, (
        posted_lectureName,
        posted_taskName,
        deadline,
        posted_memo,
        posted_classification,
        False,
        createdAt
    ))

    g.db.commit()

    message = posted_taskName + " Created"
    list_html = getTable()
    
    return render_template('index.html', 
        message=posted_lectureName + " created",
        table=list_html
    )


@app.route('/update/<id>', methods=['GET'])
def update(id):
    query_read_task = '''
    SELECT id, lectureName, taskName, deadLine, memo, classification, isSubmitted, createdAt 
    FROM task WHERE id = ?
    '''
    cur = g.db.cursor()
    cur.execute(query_read_task, (id))
    task = cur.fetchall()[0]
    return render_template('update.html',
        id=task[0],
        lectureName=task[1],
        taskName=task[2],
        deadLine=datetime.strptime(
            task[3], '%Y/%m/%d/%H/%M'
        ).strftime('%Y-%m-%dT%H:%M'),
        memo=task[4],
        classification=task[5],
        isSubmitted=task[6],
        createdAt=task[7]
    )

@app.route('/update/<id>', methods=['POST'])
def respond_update(id):
    posted_lectureName=request.form['lectureName']
    posted_taskName=request.form['taskName']
    posted_deadLine=request.form['deadLine']
    posted_memo=request.form['memo']
    posted_classification=request.form['classification']    
    posted_isSubmitted='isSubmitted' in request.form
    
    deadline = datetime.strptime(
        posted_deadLine, '%Y-%m-%dT%H:%M'
    ).strftime('%Y/%m/%d/%H/%M')
    
    query_update_task='''
    UPDATE task SET lectureName=?,taskName=?,deadLine=?,memo=?,classification=?,isSubmitted=? where id=?
    '''
    
    cur=g.db.cursor()
    cur.execute(query_update_task,(posted_lectureName,posted_taskName,deadline,posted_memo,posted_classification,posted_isSubmitted,id))
    g.db.commit()
    
    list_html = getTable()
    
    return render_template('index.html', 
        message=posted_lectureName + " updated",
        table=list_html
    )
    
    
@app.route('/delete/<id>', methods=['POST'])
def delete(id):        
    query_delete_task='''
    DELETE FROM task where id=?
    '''

    cur=g.db.cursor()
    cur.execute(query_delete_task,(id))
    g.db.commit()
    list_html = getTable()
    return render_template('index.html',
        message="deleted",
        table=list_html
    )

# お約束
if __name__ == '__main__':
    allowed_host='0.0.0.0'
    server_port=3000
    app.debug=True
    app.run(host=allowed_host,port=server_port)