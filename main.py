from gevent import monkey
monkey.patch_all()
from flask import Flask, request, render_template, send_file, after_this_request
from flask_socketio import SocketIO
from apscheduler.schedulers.background import BackgroundScheduler
import os
import time

app = Flask(__name__)
socketio = SocketIO(app, async_mode='gevent')

from rad import main as handle_entry

def delete_file(path):
    if os.path.exists(path):
        os.remove(path)
        print(f"🗑️  File deleted: {path}")
    else:
        print(f"⚠️  Error: {path} does not exist")

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        url = request.form.get('url')
        name = request.form.get('name')
        
        print(f"\n{'='*70}")
        print(f"📥 New download request received")
        print(f"URL: {url}")
        print(f"Name: {name}")
        print(f"{'='*70}\n")
        
        if url is None or name is None:
            socketio.emit('download_error', {'message': 'Missing URL or name'})
            return "Error: Missing URL or name"
        
        try:
            # Emit start event
            socketio.emit('download_started', {'message': 'Download started'})
            
            # Process the download
            pdf_path = handle_entry(url, name, socketio, callback=None)
            
            if pdf_path and os.path.exists(pdf_path):
                print(f"\n✅ PDF successfully created: {pdf_path}")
                
                # Schedule file deletion after 15 minutes
                scheduler = BackgroundScheduler()
                scheduler.add_job(
                    func=delete_file, 
                    args=[pdf_path], 
                    trigger="interval", 
                    seconds=900
                )
                scheduler.start()
                
                # Emit completion event BEFORE sending the file
                socketio.emit('download_complete', {
                    'message': 'Download completed successfully!',
                    'filename': f'{name}.pdf'
                })
                
                # Wait a bit to ensure the event is processed
                time.sleep(0.5)
                
                # Send the file to the client
                @after_this_request
                def cleanup(response):
                    print(f"📤 File sent to client")
                    return response
                
                return send_file(
                    pdf_path, 
                    as_attachment=True, 
                    download_name=f'{name}.pdf', 
                    mimetype='application/pdf'
                )
            else:
                raise Exception("PDF was not generated correctly")
                
        except AssertionError as e:
            error_msg = str(e)
            print(f"\n❌ AssertionError: {error_msg}\n")
            socketio.emit('download_error', {'message': error_msg})
            return f"Error! {error_msg}"
            
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            print(f"\n❌ Exception: {error_msg}\n")
            import traceback
            traceback.print_exc()
            socketio.emit('download_error', {'message': error_msg})
            return f"Error! {error_msg}"

    return render_template('index.html')


if __name__ == '__main__':
    from gevent.pywsgi import WSGIServer
    from geventwebsocket.handler import WebSocketHandler
    import signal
    import sys
    
    print(f"\n{'='*70}")
    print(f"🚀 Server starting...")
    print(f"🌐 Access: http://127.0.0.1:5000")
    print(f"💡 Press Ctrl+C to stop the server")
    print(f"{'='*70}\n")
    
    http_server = WSGIServer(
        ('127.0.0.1', 5000), 
        app, 
        handler_class=WebSocketHandler
    )
    
    def shutdown_handler(signum, frame):
        """Graceful shutdown handler"""
        print(f"\n\n{'='*70}")
        print(f"🛑 Interruption signal received...")
        print(f"📊 Shutting down the server gracefully...")
        print(f"{'='*70}\n")
        
        try:
            http_server.stop()
            print("✅ Server stopped successfully!")
        except Exception as e:
            print(f"⚠️  Warning during shutdown: {e}")
        finally:
            print(f"\n{'='*70}")
            print(f"👋 Goodbye!")
            print(f"{'='*70}\n")
            sys.exit(0)
    
    # Register SIGINT (Ctrl+C) and SIGTERM signal handlers
    signal.signal(signal.SIGINT, shutdown_handler)
    signal.signal(signal.SIGTERM, shutdown_handler)
    
    try:
        http_server.serve_forever()
    except KeyboardInterrupt:
        # Fallback if the signal handler doesn’t catch it
        shutdown_handler(None, None)
