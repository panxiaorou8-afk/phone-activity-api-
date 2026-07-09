from flask import Flask, request, jsonify
from supabase import create_client
import os
from datetime import datetime, timedelta
import pytz

app = Flask(__name__)

# Supabase配置
SUPABASE_URL = "https://kpzkkqokfiflzzcywbwj.supabase.co"
SUPABASE_KEY = "sb_publishable_URFykmEQYNHWjQZTuNbusQ_GX03z9gf"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

@app.route('/', methods=['GET'])
def home():
    return "Phone Activity API is running!"

@app.route('/phone/activity/recent', methods=['GET'])
def get_recent_activity():
    """获取最近的手机活动记录"""
    try:
        response = supabase.table('phone_activity') \
            .select('*') \
            .order('created_at', desc=True) \
            .limit(20) \
            .execute()
        
        activities = response.data
        
        formatted_activities = []
        for activity in activities:
            formatted_activities.append({
                'app_name': activity.get('app'),
                'event': activity.get('event', 'switch'),
                'timestamp': activity.get('created_at'),
                'time_ago': get_time_ago(activity.get('created_at'))
            })
        
        return jsonify({
            'success': True,
            'count': len(formatted_activities),
            'activities': formatted_activities
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/phone/activity/summary', methods=['GET'])
def get_activity_summary():
    """获取活动摘要"""
    try:
        two_hours_ago = datetime.now(pytz.UTC) - timedelta(hours=2)
        
        response = supabase.table('phone_activity') \
            .select('*') \
            .gte('created_at', two_hours_ago.isoformat()) \
            .order('created_at', desc=True) \
            .execute()
        
        activities = response.data
        
        if not activities:
            return jsonify({
                'success': True,
                'message': '最近2小时没有活动记录',
                'last_activity': None
            })
        
        recent_apps = []
        app_counts = {}
        
        for activity in activities[:10]:
            app = activity.get('app', 'Unknown')
            recent_apps.append({
                'app': app,
                'time': activity.get('created_at')
            })
            app_counts[app] = app_counts.get(app, 0) + 1
        
        most_used = max(app_counts.items(), key=lambda x: x[1]) if app_counts else ('Unknown', 0)
        
        return jsonify({
            'success': True,
            'last_activity': activities[0] if activities else None,
            'recent_apps': recent_apps,
            'most_used_app': most_used[0],
            'total_switches': len(activities),
            'summary': generate_summary(recent_apps, most_used[0])
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def get_time_ago(timestamp_str):
    """计算时间差"""
    if not timestamp_str:
        return 'Unknown'
    
    try:
        timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        now = datetime.now(pytz.UTC)
        diff = now - timestamp
        
        if diff.total_seconds() < 60:
            return f"{int(diff.total_seconds())}秒前"
        elif diff.total_seconds() < 3600:
            return f"{int(diff.total_seconds() / 60)}分钟前"
        else:
            return f"{int(diff.total_seconds() / 3600)}小时前"
    except:
        return 'Unknown'

def generate_summary(recent_apps, most_used_app):
    """生成活动摘要"""
    if not recent_apps:
        return "最近没有活动记录"
    
    app_names = [app['app'] for app in recent_apps[:5]]
    unique_apps = list(dict.fromkeys(app_names))
    
    if len(unique_apps) == 1:
        return f"一直在使用{unique_apps[0]}"
    elif len(unique_apps) <= 3:
        return f"在{', '.join(unique_apps)}之间切换"
    else:
        return f"频繁切换应用，主要使用{most_used_app}"

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
