from flask import Flask, jsonify
import os

app = Flask(__name__)

@app.route('/', methods=['GET'])
def home():
    return "Phone Activity API is running!"

@app.route('/phone/activity/test', methods=['GET'])
def test_api():
    return jsonify({
        'success': True,
        'message': '测试成功！API正常运行',
        'test_data': {
            'app_name': '小红书',
            'timestamp': '2026-07-09 18:30:00',
            'status': '切换应用'
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
