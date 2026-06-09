from flask import Flask, request, Response
import subprocess
import os

app = Flask(__name__)


@app.route("/")
def home():
    return {
        "status": "online",
        "service": "Opus Stream Server"
    }


@app.route("/stream")
def stream():
    url = request.args.get("url")

    if not url:
        return {"error": "Missing URL parameter"}, 400

    print(f"[STREAM] Requested URL: {url}")

    try:
        yt = subprocess.Popen(
            [
                "yt-dlp",
                "-f",
                "bestaudio",
                "-o",
                "-",
                url
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        ffmpeg = subprocess.Popen(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-i",
                "pipe:0",
                "-c:a",
                "libopus",
                "-b:a",
                "128k",
                "-f",
                "ogg",
                "pipe:1"
            ],
            stdin=yt.stdout,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

        def generate():
            try:
                while True:
                    chunk = ffmpeg.stdout.read(8192)

                    if not chunk:
                        break

                    yield chunk

            finally:
                print("[STREAM] Cleaning up processes")

                try:
                    ffmpeg.kill()
                except Exception:
                    pass

                try:
                    yt.kill()
                except Exception:
                    pass

        return Response(
            generate(),
            mimetype="audio/ogg"
        )

    except Exception as e:
        print("[ERROR]", str(e))
        return {"error": str(e)}, 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))

    print(f"Python Opus server running on port {port}")

    app.run(
        host="0.0.0.0",
        port=port,
        threaded=True
  )
