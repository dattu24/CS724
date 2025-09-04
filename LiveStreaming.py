import cv2
from flask import Flask, Response, render_template_string, stream_with_context, request

# Initialize Flask app
app = Flask(__name__)

# Open a connection to the webcam
cap = cv2.VideoCapture(0)  # Change 0 to another index if you have multiple cameras

# Global zoom level variable
zoom_level = 0.1

# HTML content for the web interface
html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Speaker Spotlight(Team-8)</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1d3557, #457b9d, #a8dadc);
            color: #f1faee;
            margin: 0;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 100vh;
            text-align: center;
        }
        h1 {
            font-size: 3rem;
            margin-bottom: 20px;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
        }
        #video-container {
            position: relative;
            width: 80%;
            max-width: 720px;
            border-radius: 15px;
            overflow: hidden;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
        }
        #webcam-stream {
            width: 100%;
            display: block;
            border-radius: 15px;
        }
        .controls {
            margin-top: 20px;
        }
        .controls button {
            margin: 10px;
            padding: 10px 20px;
            font-size: 1.2rem;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            background: linear-gradient(45deg, #457b9d, #1d3557);
            color: #f1faee;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
            transition: background 0.3s ease, transform 0.2s ease;
        }
        .controls button:hover {
            background: #1d3557;
            transform: scale(1.05);
        }
        footer {
            margin-top: 30px;
            font-size: 0.9rem;
            color: #f8f9fa;
            opacity: 0.8;
        }
        footer a {
            color: #f8f9fa;
            text-decoration: none;
            font-weight: bold;
        }
        footer a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <h1>Speaker Spotlight(Team-8)</h1>
    <div id="video-container">
        <img id="webcam-stream" src="{{ url_for('video_feed') }}" alt="Webcam Stream">
    </div>
    <div class="controls">
        <button onclick="changeZoom(0.1)">Zoom In</button>
        <button onclick="changeZoom(-0.1)">Zoom Out</button>
    </div>
    <footer>
        Made with ❤️ by <a href="https://github.com/yourprofile" target="_blank">Team-8</a>
    </footer>
    <script>
        function changeZoom(delta) {
            fetch(`/change_zoom?delta=${delta}`, { method: "POST" });
        }
    </script>
</body>
</html>
"""
prev_frame = cv2.imread("blank.jpg")
# Function to generate frames with zoom
def gen_frames():
    global zoom_level, prev_frame
    while True:
        # Load the image
        frame = cv2.imread("speaker.jpg")
        if frame is None:
            frame=prev_frame
        prev_frame = frame
        # Get frame dimensions
        height, width, _ = frame.shape
        new_width = int(width / zoom_level)
        new_height = int(height / zoom_level)

        # Ensure the dimensions don't exceed the original
        new_width = min(new_width, width)
        new_height = min(new_height, height)

        # Calculate cropping coordinates
        x1 = (width - new_width) // 2
        y1 = (height - new_height) // 2
        x2 = x1 + new_width
        y2 = y1 + new_height

        # Crop and resize frame
        cropped_frame = frame[y1:y2, x1:x2]
        frame = cv2.resize(cropped_frame, (width, height))

        # Encode frame to JPEG format
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        # Yield the frame in a format usable by the HTTP response
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')


# Route for adjusting zoom level
@app.route('/change_zoom', methods=['POST'])
def change_zoom():
    global zoom_level
    delta = float(request.args.get('delta', 0))
    zoom_level = max(1.0, zoom_level + delta)  # Prevent zoom_level from dropping below 1.0
    return ("", 204)

# Route for the video feed
@app.route('/video_feed')
def video_feed():
    return Response(stream_with_context(gen_frames()),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

# Route for the web interface
@app.route('/')
def index():
    return  render_template_string(html_content)

# Run the Flask app
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)
